import argparse
import datetime as dt
import json
import os
from pathlib import Path
import re
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request, build_opener

import yaml

DIRECTORY = Path(__file__).resolve().parent
GRAFANA_URL = "https://goldcobra3340.grafana.net"
FOLDER_UID = "learnhub-operations"
FOLDER_TITLE = "LearnHub Operations"
DASHBOARD_FILES = ("dashboard.json", "uptime-dashboard.json")
RULE_GROUP = "LearnHub Monitoring"
CONTACTS = {
    False: ("learnhub-operator-email", "LearnHub Operator Email"),
    True: ("learnhub-backup-email", "LearnHub Backup Email"),
}
SOURCE_NAMES = {
    "prometheus": "grafanacloud-goldcobra3340-prom",
    "loki": "grafanacloud-goldcobra3340-logs",
}
ALERTS_PATH = "/api/v1/provisioning/alert-rules"
CONTACTS_PATH = "/api/v1/provisioning/contact-points"
EXPRESSION = {"type": "__expr__", "uid": "-100"}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class Grafana:
    def __init__(self, token):
        self.token = token
        self.opener = build_opener(NoRedirect())

    def request(self, method, path, body=None, missing_ok=False):
        request = Request(
            GRAFANA_URL + path,
            data=json.dumps(body).encode() if body is not None else None,
            method=method,
            headers={
                "Accept": "application/json",
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.token}",
            },
        )
        try:
            with self.opener.open(request, timeout=30) as response:
                raw = response.read()
                return json.loads(raw) if raw else None
        except HTTPError as error:
            if missing_ok and error.code == 404:
                return None
            try:
                response = json.loads(error.read(4096))
            except (OSError, ValueError):
                response = {}
            message = response.get("message", "") if isinstance(response, dict) else ""
            if not isinstance(message, str):
                message = ""
            for sensitive_value in (self.token, os.getenv("GRAFANA_ALERT_EMAIL")):
                if sensitive_value:
                    message = message.replace(sensitive_value, "[redacted]")
            detail = " ".join(message.split())[:300]
            uid = body.get("uid") if isinstance(body, dict) else None
            resource = f" ({uid})" if uid else ""
            suffix = f". {detail}" if detail else ""
            raise RuntimeError(f"Grafana {method} {path}{resource} returned HTTP {error.code}{suffix}") from None

    def get(self, path, missing_ok=False):
        return self.request("GET", path, missing_ok=missing_ok)


def prod_gate(holidays):
    # Asia/Dhaka = UTC+6 throughout the operating window.
    terms = [
        "(day_of_week() >= bool 1)", "(day_of_week() <= bool 5)",
        "(hour() >= bool 3)", "(hour() < bool 11)",
    ]
    for day in sorted(holidays):
        start = dt.datetime.combine(day, dt.time(3), tzinfo=dt.timezone.utc)
        end = start + dt.timedelta(hours=8)
        terms.append(f"(1 - vector((time() >= bool {int(start.timestamp())}) "
                     f"* (time() < bool {int(end.timestamp())})))")
    return " * ".join(terms)


def workload_rules(workloads):
    rules = []
    for name, kind in workloads.items():
        metric = {
            "deployment": "kube_deployment_status_replicas_available",
            "statefulset": "kube_statefulset_status_replicas_ready",
        }[kind]
        query = (
            f'(1 - ((max({metric}{{cluster="@cluster@",namespace="@cluster@",{kind}="{name}"}})'
            ' or vector(0)) >= bool 1))'
            ' * (max(up{cluster="@cluster@",job="learnhub-kube-state"}) or vector(0))'
        )
        rules.append({
            "id": name,
            "title": f"{name} unavailable",
            "pending": "3m",
            "condition": "$A > 0",
            "query": query,
        })
    return rules


def data_query(reference, source, expression):
    model = {"refId": reference, "datasource": source, "expr": expression}
    if source["type"] == "loki":
        model["queryType"] = "instant"
    else:
        model.update(instant=True, range=False)
    return {
        "refId": reference,
        "datasourceUid": source["uid"],
        "queryType": "",
        "relativeTimeRange": {"from": 1200, "to": 0},
        "model": model,
    }


def rule_payloads(config, sources, org_id, holidays):
    definitions = config["rules"] + workload_rules(config["workloads"])
    for environment in ("dev", "prod"):
        cluster = f"learnhub-{environment}"
        for definition in definitions:
            is_backup = definition.get("backup", False)
            if (is_backup or definition.get("prod_only", False)) and environment != "prod":
                continue
            query = definition["query"].replace("@cluster@", cluster)
            data = [data_query("A", sources[definition.get("source", "prometheus")], query)]
            condition = definition["condition"]
            if environment == "prod":
                data.append(data_query("B", sources["prometheus"], prod_gate(holidays)))
                condition = f"({condition}) && ($B > 0)"
            data.append({
                "refId": "C",
                "datasourceUid": EXPRESSION["uid"],
                "queryType": "",
                "relativeTimeRange": {"from": 0, "to": 0},
                "model": {"refId": "C", "type": "math", "expression": condition,
                          "datasource": EXPRESSION},
            })
            title = f"{environment.upper()} {definition['title']}"
            yield {
                "uid": f"learnhub-{environment}-{definition['id']}",
                "title": title,
                "ruleGroup": RULE_GROUP,
                "folderUID": FOLDER_UID,
                "orgID": org_id,
                "for": definition["pending"],
                "condition": "C",
                "data": data,
                "noDataState": "OK",
                "execErrState": "KeepLast",
                "isPaused": False,
                "annotations": {
                    "summary": title,
                    "runbook_url": "https://github.com/mirakib/skillforge-lms/blob/main/docs/monitoring.md",
                },
                "labels": {"team": "learnhub", "cluster": cluster},
                "notification_settings": {
                    "receiver": CONTACTS[is_backup][1],
                    "group_by": ["alertname", "cluster", "job_name"],
                    "group_wait": "15s",
                    "group_interval": "5m",
                    "repeat_interval": "8h",
                },
            }


def dashboard_payload(sources, filename):
    dashboard = json.loads((DIRECTORY / filename).read_text(encoding="utf-8"))
    panels = list(dashboard["panels"])
    while panels:
        panel = panels.pop()
        panels.extend(panel.get("panels", []))
        panel_source = panel.get("datasource")
        if panel_source is not None:
            panel["datasource"] = sources[panel_source["type"]]
        for target in panel.get("targets", []):
            source = target.get("datasource") or panel_source
            if source is None:
                raise ValueError(f"Dashboard panel {panel.get('title', '')!r} has a query without a data source")
            target["datasource"] = sources[source["type"]]
    return dashboard


def dashboard_payloads(sources):
    dashboards = [dashboard_payload(sources, filename) for filename in DASHBOARD_FILES]
    uids = [dashboard["uid"] for dashboard in dashboards]
    if any(not isinstance(uid, str) or not uid for uid in uids) or len(set(uids)) != len(uids):
        raise ValueError("Grafana dashboards require distinct, non-empty UIDs")
    return dashboards


def publish(client, dashboards, rules, email):
    folder = client.get(f"/api/folders/{FOLDER_UID}", missing_ok=True)
    if folder is not None and folder["title"] != FOLDER_TITLE:
        raise RuntimeError(f"Grafana folder UID {FOLDER_UID} belongs to another folder")

    for dashboard in dashboards:
        existing = client.get(f"/api/dashboards/uid/{dashboard['uid']}", missing_ok=True)
        if existing and existing["meta"]["folderUid"] != FOLDER_UID:
            raise RuntimeError(f"Dashboard UID {dashboard['uid']} belongs to another folder")

    if folder is None:
        client.request("POST", "/api/folders", {"uid": FOLDER_UID, "title": FOLDER_TITLE})
    for dashboard in dashboards:
        client.request("POST", "/api/dashboards/db", {
            "dashboard": dashboard,
            "folderUid": FOLDER_UID,
            "overwrite": True,
            "message": "Publish LearnHub monitoring from Git",
        })

    existing_contacts = {contact["uid"]: contact for contact in client.get(CONTACTS_PATH)}
    for is_backup, (uid, name) in CONTACTS.items():
        contact = {
            "uid": uid,
            "name": name,
            "type": "email",
            "settings": {"addresses": email, "singleEmail": True},
            "disableResolveMessage": is_backup,
        }
        if uid in existing_contacts:
            if existing_contacts[uid]["name"] != name or existing_contacts[uid]["type"] != "email":
                raise RuntimeError(f"Contact point UID {uid} belongs to another contact point")
            client.request("PUT", f"{CONTACTS_PATH}/{uid}", contact)
        else:
            client.request("POST", CONTACTS_PATH, contact)

    for rule in rules:
        path = f"{ALERTS_PATH}/{rule['uid']}"
        current = client.get(path, missing_ok=True)
        if current:
            if current["folderUID"] != FOLDER_UID or current["ruleGroup"] != RULE_GROUP:
                raise RuntimeError(f"Alert UID {rule['uid']} belongs to another rule group")
            client.request("PUT", path, rule)
        else:
            client.request("POST", ALERTS_PATH, rule)


def main():
    parser = argparse.ArgumentParser(description="Publish the LearnHub Grafana dashboard and alerts.")
    parser.add_argument("--validate", action="store_true", help="Parse configuration without contacting Grafana")
    args = parser.parse_args()
    config = yaml.safe_load((DIRECTORY / "alerts.yaml").read_text(encoding="utf-8"))
    holidays = {dt.date.fromisoformat(day) for day in os.getenv("GRAFANA_PROD_EXCLUDED_DATES", "").split()}
    if args.validate:
        sources = {kind: {"type": kind, "uid": name} for kind, name in SOURCE_NAMES.items()}
        dashboards = dashboard_payloads(sources)
        rules = list(rule_payloads(config, sources, 1, holidays))
        if len({rule["uid"] for rule in rules}) != len(rules):
            raise ValueError("Duplicate alert rule UIDs")
        print(f"Parsed {len(dashboards)} dashboards and {len(rules)} alert rules")
        return

    token = os.environ.get("GRAFANA_SERVICE_ACCOUNT_TOKEN", "")
    email = os.environ.get("GRAFANA_ALERT_EMAIL", "")
    if not token or not re.fullmatch(r"[^@\s,;]+@[^@\s,;]+\.[^@\s,;]+", email):
        raise ValueError("Set the Grafana publishing token and one alert recipient address")
    client = Grafana(token)
    org_id = client.get("/api/org")["id"]
    sources = {}
    for kind, name in SOURCE_NAMES.items():
        source = client.get(f"/api/datasources/name/{name}")
        if source["type"] != kind:
            raise ValueError(f"Grafana data source {name} has the wrong type")
        sources[kind] = {"type": kind, "uid": source["uid"]}
    dashboards = dashboard_payloads(sources)
    rules = list(rule_payloads(config, sources, org_id, holidays))
    publish(client, dashboards, rules, email)
    print(f"Published {len(dashboards)} dashboards and {len(rules)} alert rules")
    for dashboard in dashboards:
        print(f"{dashboard['title']}: {GRAFANA_URL}/d/{dashboard['uid']}")


if __name__ == "__main__":
    try:
        main()
    except (KeyError, OSError, RuntimeError, ValueError, yaml.YAMLError) as error:
        raise SystemExit(str(error)) from None
