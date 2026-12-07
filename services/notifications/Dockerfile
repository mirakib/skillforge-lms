FROM dhi.io/node:24-debian13-dev AS dependencies
WORKDIR /app
COPY services/notifications/package.json services/notifications/package-lock.json ./
RUN --mount=type=cache,target=/root/.npm \
    npm ci --omit=dev --no-audit --no-fund

FROM dhi.io/node:24-debian13
ENV NODE_ENV=production
WORKDIR /app

COPY --from=dependencies /app/node_modules ./node_modules
COPY services/notifications/package.json services/notifications/events.js services/notifications/server.js ./

USER 65532:65532
ENTRYPOINT ["node"]
CMD ["server.js"]
