{{- define "learnhub.nginxConfig" -}}
{{- tpl (.Files.Get "files/nginx.conf") . -}}
{{- end -}}

{{- define "learnhub.databaseEnv" -}}
- name: DB_HOST
  valueFrom:
    configMapKeyRef:
      name: learnhub-settings
      key: DB_HOST
- name: DB_USER
  value: {{ .app.databaseUser | quote }}
- name: DB_NAME
  value: {{ .app.database | quote }}
- name: DB_PASSWORD
  valueFrom:
    secretKeyRef:
      name: {{ .secret | quote }}
      key: password
{{- end -}}

{{- define "learnhub.brokerEnv" -}}
- name: AMQP_HOST
  valueFrom:
    configMapKeyRef:
      name: learnhub-settings
      key: AMQP_HOST
- name: AMQP_USER
  valueFrom:
    configMapKeyRef:
      name: learnhub-settings
      key: AMQP_USER
- name: AMQP_PASSWORD
  valueFrom:
    secretKeyRef:
      name: {{ .Values.existingSecrets.rabbitmq | quote }}
      key: password
{{- end -}}
