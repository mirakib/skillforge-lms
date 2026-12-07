FROM dhi.io/node:24-debian13-dev AS build
WORKDIR /app
COPY services/frontend/package.json services/frontend/package-lock.json ./
RUN --mount=type=cache,target=/root/.npm \
    npm ci --no-audit --no-fund

COPY services/frontend/index.html services/frontend/vite.config.js ./
COPY services/frontend/src/ ./src/
RUN npm run build

# The statically linked BusyBox binary runs the Compose HTTP health check.
FROM dhi.io/alpine-base:3.23-dev AS healthcheck
RUN apk add --no-cache --repository https://dl-cdn.alpinelinux.org/alpine/v3.23/main busybox-static

FROM dhi.io/nginx:1.30-debian13
COPY --from=healthcheck /bin/busybox.static /usr/local/bin/busybox
COPY services/frontend/nginx.conf /etc/nginx/nginx.conf
COPY --from=build /app/dist/ /usr/share/nginx/html/

USER 65532:65532
ENTRYPOINT ["nginx"]
CMD ["-g", "daemon off;"]
