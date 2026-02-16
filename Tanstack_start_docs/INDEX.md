# TanStack Start 文档索引

TanStack Start 是一个基于 TanStack Router 和 Vite 构建的全栈 React 框架，提供 SSR、流式渲染、服务器函数等功能。

---

## 入门指南

| 文档 | 路径 | 内容简介 |
|------|------|---------|
| [概述](./overview.md) | `./overview.md` | TanStack Start 介绍、核心功能、与 TanStack Router 的关系、当前限制（不支持 RSC） |
| [入门指南](./getting-started.md) | `./getting-started.md` | 迁移指南入口、新项目创建方式（CLI、示例、从零构建） |
| [快速开始](./quick-start.md) | `./quick-start.md` | CLI 创建命令、官方示例列表（Basic、Auth、React Query、Clerk 等） |
| [从零构建](./build-from-scratch.md) | `./build-from-scratch.md` | 手动搭建项目：TypeScript 配置、依赖安装、Vite 配置、路由配置、根组件、首个路由 |
| [框架对比](./comparison.md) | `./comparison.md` | TanStack Start vs Next.js vs React Router 功能对比表、哲学差异、选择建议 |
| [从 Next.js 迁移](./migrate-from-next-js.md) | `./migrate-from-next-js.md` | 完整迁移步骤：路由概念对比、动态路由、链接、图片、服务器函数、数据获取 |

---

## 核心指南 (guide/)

### 路由与导航

| 文档 | 路径 | 内容简介 |
|------|------|---------|
| [路由](./guide/routing.md) | `./guide/routing.md` | 文件路由、根路由、HeadContent/Outlet/Scripts 组件、嵌套路由、路由类型 |

### 服务器功能

| 文档 | 路径 | 内容简介 |
|------|------|---------|
| [服务器函数](./guide/server-functions.md) | `./guide/server-functions.md` | createServerFn 用法、参数验证（Zod）、错误处理、重定向、notFound、高级主题 |
| [服务器路由](./guide/server-routes.md) | `./guide/server-routes.md` | API 端点定义、HTTP 方法处理器、动态参数、通配符、中间件、JSON 响应 |
| [中间件](./guide/middleware.md) | `./guide/middleware.md` | 请求中间件 vs 服务器函数中间件、中间件组合、上下文管理、全局中间件 |
| [服务器入口点](./guide/server-entry-point.md) | `./guide/server-entry-point.md` | 自定义服务器处理器、请求上下文类型注册、服务器配置 |
| [客户端入口点](./guide/client-entry-point.md) | `./guide/client-entry-point.md` | 客户端 hydrate、错误处理、开发/生产环境差异 |
| [静态服务器函数](./guide/static-server-functions.md) | `./guide/static-server-functions.md` | 实验性功能：构建时执行并缓存服务器函数结果 |
| [流式数据传输](./guide/streaming-data-from-server-functions.md) | `./guide/streaming-data-from-server-functions.md` | ReadableStream、异步生成器实现类型安全的流式数据 |

### 渲染模式

| 文档 | 路径 | 内容简介 |
|------|------|---------|
| [执行模型](./guide/execution-model.md) | `./guide/execution-model.md` | 同构代码原理、服务器/客户端环境、createServerOnlyFn/createClientOnlyFn/createIsomorphicFn |
| [代码执行模式](./guide/code-execution-patterns.md) | `./guide/code-execution-patterns.md` | 渐进增强、环境感知存储、常见错误模式、生产检查清单 |
| [选择性 SSR](./guide/selective-ssr.md) | `./guide/selective-ssr.md` | 按路由控制 SSR：ssr: true/false/'data-only'、函数形式、继承规则 |
| [SPA 模式](./guide/spa-mode.md) | `./guide/spa-mode.md` | 禁用 SSR 的静态 Shell 模式、配置选项、重定向规则、自定义渲染 |
| [静态预渲染](./guide/static-prerendering.md) | `./guide/static-prerendering.md` | 构建时生成静态 HTML、自动路由发现、链接爬取 |
| [ISR 增量静态再生](./guide/isr.md) | `./guide/isr.md` | Cache-Control 策略、CDN 缓存、按需重新验证、多层缓存 |
| [Hydration 错误](./guide/hydration-errors.md) | `./guide/hydration-errors.md` | 服务器/客户端不匹配原因、5 种解决策略（匹配、Cookie、ClientOnly、选择性 SSR、抑制） |

### 认证与安全

| 文档 | 路径 | 内容简介 |
|------|------|---------|
| [认证概述](./guide/authentication-overview.md) | `./guide/authentication-overview.md` | 认证 vs 授权、架构模式、合作伙伴方案（Clerk、WorkOS）、OSS 方案、决策指南 |
| [认证实现](./guide/authentication.md) | `./guide/authentication.md` | DIY 实现：服务器函数、会话管理、路由保护、RBAC、OAuth、密码重置、安全最佳实践 |

### 数据与环境

| 文档 | 路径 | 内容简介 |
|------|------|---------|
| [数据库](./guide/databases.md) | `./guide/databases.md` | 数据库集成方式、推荐方案（Neon、Convex、Prisma Postgres） |
| [环境变量](./guide/environment-variables.md) | `./guide/environment-variables.md` | VITE_ 前缀规则、.env 文件层级、类型安全、常见问题排查 |
| [环境函数](./guide/environment-functions.md) | `./guide/environment-functions.md` | createIsomorphicFn、createServerOnlyFn、createClientOnlyFn、Tree Shaking |

### SEO 与优化

| 文档 | 路径 | 内容简介 |
|------|------|---------|
| [SEO](./guide/seo.md) | `./guide/seo.md` | 文档头管理、动态 Meta 标签、Open Graph、结构化数据(JSON-LD)、Sitemap、robots.txt |
| [LLM 优化 (LLMO)](./guide/llmo.md) | `./guide/llmo.md` | AI 优化：结构化数据、机器可读端点、内容最佳实践、llms.txt |
| [可观测性](./guide/observability.md) | `./guide/observability.md` | Sentry 集成、内置日志模式、健康检查、性能指标、New Relic/OpenTelemetry 集成 |

### 部署与集成

| 文档 | 路径 | 内容简介 |
|------|------|---------|
| [托管部署](./guide/hosting.md) | `./guide/hosting.md` | 部署指南：Cloudflare Workers、Netlify、Nitro、Vercel、Node.js、Bun、Appwrite Sites |
| [Tailwind CSS 集成](./guide/tailwind-integration.md) | `./guide/tailwind-integration.md` | Tailwind v4（Vite 插件）和 v3（PostCSS）配置步骤 |
| [路径别名](./guide/path-aliases.md) | `./guide/path-aliases.md` | tsconfig paths 配置、vite-tsconfig-paths 插件 |

### 其他功能

| 文档 | 路径 | 内容简介 |
|------|------|---------|
| [Markdown 渲染](./guide/rendering-markdown.md) | `./guide/rendering-markdown.md` | 静态 Markdown（content-collections）、动态 Markdown（GitHub 获取）、Shiki 语法高亮 |
| [错误边界](./guide/error-boundaries.md) | `./guide/error-boundaries.md` | 默认错误组件配置、按路由自定义 errorComponent |

---

## 教程 (tutorial/)

| 文档 | 路径 | 内容简介 |
|------|------|---------|
| [调用外部 API](./tutorial/fetching-external-api.md) | `./tutorial/fetching-external-api.md` | 使用 TMDB API 构建电影发现应用：服务器函数、路由 loader、UI 组件、数据流图解 |
| [文件读写](./tutorial/reading-writing-file.md) | `./tutorial/reading-writing-file.md` | 构建 DevJokes 全栈应用：JSON 文件存储、表单提交、router.invalidate()、数据流图解 |

---

## 目录结构

```
Tanstack_start_docs/
├── INDEX.md                    # 本索引文档
├── overview.md                 # 概述
├── getting-started.md          # 入门指南
├── quick-start.md              # 快速开始
├── build-from-scratch.md       # 从零构建
├── comparison.md               # 框架对比
├── migrate-from-next-js.md     # 从 Next.js 迁移
├── guide/                      # 核心指南
│   ├── routing.md
│   ├── server-functions.md
│   ├── server-routes.md
│   ├── middleware.md
│   ├── server-entry-point.md
│   ├── client-entry-point.md
│   ├── static-server-functions.md
│   ├── streaming-data-from-server-functions.md
│   ├── execution-model.md
│   ├── code-execution-patterns.md
│   ├── selective-ssr.md
│   ├── spa-mode.md
│   ├── static-prerendering.md
│   ├── isr.md
│   ├── hydration-errors.md
│   ├── authentication-overview.md
│   ├── authentication.md
│   ├── databases.md
│   ├── environment-variables.md
│   ├── environment-functions.md
│   ├── seo.md
│   ├── llmo.md
│   ├── observability.md
│   ├── hosting.md
│   ├── tailwind-integration.md
│   ├── path-aliases.md
│   ├── rendering-markdown.md
│   └── error-boundaries.md
└── tutorial/                   # 教程
    ├── fetching-external-api.md
    └── reading-writing-file.md
```

---

## 快速参考

### 核心 API

| API | 用途 |
|-----|------|
| `createFileRoute` | 定义文件路由 |
| `createRootRoute` | 定义根路由 |
| `createServerFn` | 创建服务器函数 |
| `createMiddleware` | 创建中间件 |
| `createIsomorphicFn` | 创建同构函数 |
| `createServerOnlyFn` | 创建仅服务器函数 |
| `createClientOnlyFn` | 创建仅客户端函数 |

### 关键组件

| 组件 | 用途 |
|------|------|
| `<Outlet />` | 渲染子路由 |
| `<HeadContent />` | 渲染 head 标签内容 |
| `<Scripts />` | 渲染客户端脚本 |
| `<ClientOnly />` | 仅客户端渲染 |
| `<Link />` | 路由导航链接 |

### 常用 Hook

| Hook | 用途 |
|------|------|
| `Route.useLoaderData()` | 获取 loader 数据 |
| `Route.useParams()` | 获取路由参数 |
| `Route.useSearch()` | 获取查询参数 |
| `useRouter()` | 获取路由器实例 |
| `useHydrated()` | 检查是否已 hydrate |
