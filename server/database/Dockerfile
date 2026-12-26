FROM node:24-bookworm-slim
WORKDIR /app
COPY package*.json ./
RUN npm ci --omit=dev --no-audit --no-fund
COPY app.js dealership.js review.js ./
COPY data data
USER node
EXPOSE 3030
HEALTHCHECK --interval=10s --timeout=5s --start-period=15s CMD node -e "fetch('http://127.0.0.1:3030/health').then(r => process.exit(r.ok ? 0 : 1))"
CMD ["node", "app.js"]
