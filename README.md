# zero-to-tech-4-1 · Next.js 迁移练习

这个项目原来使用 React + Vite，现在已按照“零到全栈”模块 4.5 的方式迁移到 Next.js。页面内容、组件拆分和 anime.js 动画保持不变，入口和路由交给 Next.js 管理。

## 运行项目

项目根目录的 `.env.example` 是前后端共用的配置模板，注释标明各项的配置位置。
本地开发时，在 `.env.local` 填入 `NEXT_PUBLIC_API_BASE_URL=http://localhost:8000`，
在 `backend/.env` 填入 `ALLOWED_ORIGINS=http://localhost:3000`。

```bash
npm install
npm run dev
```

浏览器打开 <http://localhost:3000>。

## 模块 7.1 部署

前端构建时读取 `.env.production.local` 中的 `NEXT_PUBLIC_API_BASE_URL`。
部署时将该值设为浏览器可访问的后端地址，例如 `http://SERVER_HOST:8000`。
同名变量若已在 `.env.local` 中配置，生产构建优先使用 `.env.production.local`。

```bash
npm ci
npm run build
```

由 Nginx 提供 `out/` 中的静态文件，保留 `_next/` 和 `text-lab/index.html` 等目录结构。
使用同一个服务器主机名或 IP 访问前端和后端，便于浏览器携带会话 Cookie。

后端在 `backend/` 下运行。在 `backend/.env` 中设置 `ALLOWED_ORIGINS=http://SERVER_HOST`，
填写浏览器实际打开的前端源。如果需要允许多个源，用逗号分隔。

```bash
cd backend
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
nohup .venv/bin/fastapi run > backend.log 2>&1 &
```

前端使用 TCP 80，后端使用 TCP 8000。部署后用两个独立浏览器会话分别提交分析，
确认各自只看到自己的历史记录。

## 项目结构

```text
app/
  layout.jsx          全站 HTML 外壳和全局 CSS
  page.jsx            首页，对应 /
  text-lab/page.jsx   文字实验室，对应 /text-lab
src/
  components/         React 组件
  css/                页面样式
data/
  site.js             页面内容数据
next.config.mjs       Next.js 配置
```

## 从 React + Vite 到 Next.js 的变化

- 删除了 Vite 的 `index.html`、`vite.config.js`、`src/main.jsx` 和 `src/App.jsx`。
- `app/layout.jsx` 取代原来的 HTML 外壳和 React 挂载入口。
- `app/page.jsx` 与 `app/text-lab/page.jsx` 使用文件夹定义两个真实 URL。
- 导航由普通链接回调改为 Next.js 的 `Link` 和 `usePathname`。
- 使用浏览器状态、事件或动画的组件通过 `"use client"` 标记为客户端组件。
- 纯展示组件仍是服务端组件，可由 Next.js 预先生成 HTML。
- 页面文案集中在 `data/site.js`，组件负责展示，输入框由 React state 驱动字数统计。

这仍然是 React：Next.js 建立在 React 之上，并补充了路由、服务端渲染、构建和部署等能力。
