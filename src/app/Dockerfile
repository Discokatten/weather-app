# FROM node:24-slim AS base
# RUN apk add --no-cache libc6-compat
# WORKDIR /app

# FROM base AS deps
# COPY package.json package-lock.json ./
# RUN npm ci

# FROM base AS dev
# COPY --from=deps /app/node_modules ./node_modules
# COPY package.json package-lock.json ./
# CMD ["npm", "run", "dev"]

# FROM base AS builder
# COPY --from=deps /app/node_modules ./node_modules
# COPY . .
# RUN npm run build

# FROM base AS runner
# ENV NODE_ENV=production
# ENV HOSTNAME=0.0.0.0
# ENV PORT=3000
# ENV NEXT_TELEMETRY_DISABLED=1

# RUN addgroup --system --gid 1001 nodejs \
#  && adduser --system --uid 1001 nextjs

# COPY --from=builder /app/public ./public
# RUN mkdir .next && chown nextjs:nodejs .next

# COPY --from=builder --chown=nextjs:nodejs /app/.next/standalone ./
# COPY --from=builder --chown=nextjs:nodejs /app/.next/static ./.next/static

# USER nextjs
# EXPOSE 3000
# CMD ["node", "server.js"]

FROM node:24-slim AS base
WORKDIR /app

FROM base AS deps
COPY package.json package-lock.json ./
RUN npm ci

FROM base AS builder
COPY --from=deps /app/node_modules ./node_modules
COPY . .
RUN npm run build

FROM base AS dev
COPY --from=deps /app/node_modules ./node_modules
COPY package.json package-lock.json ./
CMD ["npm", "run", "dev"]