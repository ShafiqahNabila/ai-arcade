FROM node:22-slim AS build
WORKDIR /web
COPY web/package*.json ./
RUN npm install
COPY web/ ./
RUN npm run build

FROM node:22-slim
WORKDIR /web
COPY --from=build /web/.output ./.output
USER node
ENV HOST=0.0.0.0 PORT=3100
EXPOSE 3100
CMD ["node", ".output/server/index.mjs"]
