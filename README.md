# 推隙 · 教室移动黑板滑轮走行偏路修正

柏屿社区教室用桌面模型演示移动黑板经过粉笔标线。助教原来只记平均偏向，容易把中段超界当成合格，也常在更改模拟套轮设置后沿用上一轮签名。推隙按轮距、滚面与模拟速度估计偏航区间，按原轨三个刻位见证，变更居中档后开启独立周期。数据来自离线模拟，用于课程工位演示。

```sh
cp .env.example .env
docker compose up -d --build --wait
curl -fsS http://127.0.0.1:18508/health
docker compose exec -T backend python -m scripts.seed_demo
```

网关、直连 API 和数据库的端口为 18508、19508、18008。HTTP 契约在 `/openapi.json`。Nginx、FastAPI、worker、PostgreSQL、Redis 各自探活，常用配置在 `.env`。

| 角色 | 演示密码 | 工作 |
|---|---|---|
| operator | `operator-hexin-demo` | 建走行单、见证三点、改模拟居中档 |
| admin | `admin-hexin-demo` | 独立签证合格周期 |
| viewer | `viewer-hexin-demo` | 查轮对、模型带、现场点位和签证 |

## 工位演示

1. 08:30，查询 `FRAME-NORTH` 的滚轮组合 `CASTER-R42`，在 `TRACK-BLUE` 登记速度 24。
2. 后台分开用 132 条训练、44 条校准算覆盖目标 90% 的区间，区间整体在 4.2 mm 标线以内。
3. 模拟第 25 刻实测偏 4.9 mm，整轮标记超界，不能签证。
4. 原档位 1.0 不能向相反方向改成 0.6；改成 1.8 形成第二周期，重新拟合区间。
5. 在原轨重测 0、25、50，三点均在允差内。管理员签 `LOCKPOS-079`，凭证明确引用第二周期。
6. 另一次走行选择更窄的 `TRACK-STRICT`，模型区间本身越限，直接阻断见证流程。

## 越线换档排档

越线（`witness_hold`）的走行单可上报两个备选居中档，排下节课的一趟中段试走：

```sh
curl -fsS -X POST http://127.0.0.1:18508/travel-orders/1/gear-plan \
  -H "Authorization: Bearer $TOKEN" -H 'content-type: application/json' \
  -d '{"candidates":[1.7,2.4]}'
```

- 用教室现有 176 条试走记录拟合 Ridge 中线，按本周期第 25 刻见证锚定同一块板的中段偏移，两档各报一个中段预报 `near_mid_mm`、`far_mid_mm`，同步接口，连报 32 张也在秒级。
- 离原档位近的为调近档（省一次大幅调轮），远的为调远档（有时离线边更远）；预报在线内（压线也算）的调近档优先留下，否则留在线内的调远档，两档都在线外则 `chosen_trim` 留空。
- 同一周期只认一份安排：两人同时提交或断线重试都返回已定排档，两档预报与选定档不再改，走行单的原档位和实走周期照旧。
- 助教回原单 `GET /travel-orders/{id}` 查 `gear_plans`，看两档各自的中段预报和下节课试哪一档。

`python -m scripts.verify_gear_forecast` 复核排档契约：普通工位与持续偏右工位各复走 32 趟，中段预报与复走读数平均相差不超过 0.2 mm（带正负号），32 张连报远低于 3 秒。

点模型用 Ridge，校准半径取绝对残差排列第 `ceil((n+1)*0.9)` 项，另存样本指纹。按轮对与轨道限制速度范围。读入口 `/frames/{code}`、`/tracks/{code}`、`/travel-orders/{id}`，业务写入口挂在走行单。四组 SQL 定义资产、周期区间、测点、对轨签证。本地可使用 `backend/requirements.txt`、`uvicorn main:app` 和 `python -m core.queue_worker`。许可证见 `LICENSE`。
