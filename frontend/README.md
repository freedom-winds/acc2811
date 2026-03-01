# Frontend - 班费管理系统

## 技术栈
- Vue 3 + Composition API + `<script setup>`
- Vite + TypeScript
- Pinia + Vue Router
- Axios
- TailwindCSS

## 启动
```bash
cd frontend
npm install
npm run dev
```

默认开发地址：`http://127.0.0.1:5173`

后端默认地址：`http://127.0.0.1:28119`

## 环境变量
复制 `.env.example` 为 `.env` 后按需修改：

- `VITE_BACKEND_ORIGIN`：Vite 代理后端地址（开发态）
- `VITE_API_BASE_URL`：Axios API 基础路径，默认 `/api/v1`

## 页面与能力
- `/login`：登录
- `/force-reset-password`：强制改密（全屏，无顶栏）
- `/board`：公示板首页
  - 时间轴倒序
  - 图片九宫格预览 + 全屏 Lightbox
  - Super 可在支出卡片执行 修改/设为报销/拒绝报销/撤销/删除
- `/expense-submit`：Admin/Super 报销提交页（1-9 张多图校验）
- `/super`：Super 管理台
  - 用户角色管理（下拉 admin/user）
  - 收入创建与修改
  - 收班费创建与修改（线上/线下联动）
  - 时间范围导出 Excel

## 关键实现
- 路由守卫：鉴权 + 强制改密拦截 + 角色授权
- Pinia 拆分：`auth` / `fund` / `users` / `uploadQueue`
- Axios 拦截器：
  - 自动附加 `Bearer Token`
  - `403 + force_reset_pwd` 自动跳转改密页
  - `401` 自动清空会话并回登录页

## 目录
```text
src/
  api/
  components/
    board/
    common/
    forms/
    layout/
  router/
  stores/
  types/
  utils/
  views/
```

## 构建
```bash
npm run build
```
