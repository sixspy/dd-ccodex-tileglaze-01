# 瓷砖施釉窑台（tileglaze）

- **所属领域**：应用开发  
- **子方向**：全栈开发  
- **栈**：FastAPI + Vue 3（CDN）+ SQLite + 单服务 Docker Compose  
- **端口**：13811

## 架构要点

- **主界面**：MES 数据表（筛选条 + 可排序表 + 行展开明细），绿窑深色主题；**非**看板/向导侧栏/时间轴/KPI 弹窗主导航。
- **后端包**：`backend/mes/`（`glaze_line` / `kiln_cars` / `spray_booth` / `qc_delta` / `reclaim`）+ `backend/bootstrap/`（`db` / `operators`）。
- **MES 风格 API**：`/api/mes/runs?status=&q=&car=`、`/api/mes/runs/{id}`、`/api/mes/cars`、`/api/mes/reclaim`。

## 一键起

```bash
docker compose up -d --build
```

本机开发：

```bash
pip install -r requirements.txt
uvicorn app:app --reload --port 13811
pytest -q
```

默认席位：**glaze01 / glaze01**

## 空桩

见 `CUTS.md` 与 `backend/mes/cut_hooks/`（15 处切口预留）。

## 前端页签

1. **淋釉批次** — MES 主数据表（筛选 / 排序 / 行展开联检闸）
2. **窑车** — 清扫与窑压态
3. **回收釉** — 桶号查询与对齐态
4. **喷釉位** — 喷枪对中与占用

开发时可另访 `/api/mes/schedule`、`/api/mes/dispatch` 等只读辅助接口。
