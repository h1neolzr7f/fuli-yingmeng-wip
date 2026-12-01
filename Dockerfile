# syntax=docker/dockerfile:1

FROM node:22-alpine
WORKDIR /app

ENV HOST=0.0.0.0 \
    PORT=3000

COPY . /app
RUN adduser -S fly && chown -R fly /app
USER fly
EXPOSE 3000

HEALTHCHECK --interval=15s --timeout=3s --retries=3 \
  CMD wget -qO- http://127.0.0.1:3000/ >/dev/null || exit 1

CMD ["node", "server.js"]
