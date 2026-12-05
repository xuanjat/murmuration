# 02·Matrix通信层：自托管即时通信

- 配套：[01-网络架构](01-网络架构.md) · [05-运维与监控](05-运维与监控.md)

## Synapse服务端

- **发行版**：matrix-synapse 1.166.0，venv `/home/<service-user>/cluster/py312`（Ubuntu 26.04无apt包，pip安装；conda库sqlite无fts4，已用系统libsqlite3替换软链修复）；
- **server_name**：`cluster.lan`（示例值，部署自定）；SQLite，单进程systemd `matrix-synapse.service`（User=`<service-user>`）；
- **监听**：127.0.0.1＋192.168.50.20双绑:8008（client资源）；
- **注册**：关闭（enable_registration false），建号走`register_new_matrix_user`＋shared secret；
- **账号**：@user（操作员，admin）、@agent-bot（服务端bot）、@tangyuan-agent（操作端bot）；房间`#cluster-general:cluster.lan`。

## Element Web客户端

v1.12.36解压至`/var/www/element`（nginx `cluster-element`站点，listen 192.168.50.20:8080）；`config.json`指向`http://192.168.50.20:8008`。

## 校园直连入口（3091）

操作员免隧道直连：`http://<nuomi-ip>:3091/`（nginx `campus-entry`站点，ufw校园段放行）：

- `/_matrix/`反代127.0.0.1:8008（透传Origin头，CORS同源免忧）；
- `/cluster-monitor.html`托管轻量监视台（登录/别名解析/sync实测全通）。

## 隧道束（操作端/消费端）

操作端四条ssh -L/-R：

| 隧道 | 方向 | 用途 |
|---|---|---|
| 18008→127.0.0.1:8008 | -L | Synapse |
| 18081→127.0.0.1:8080 | -L | Element Web |
| 18000→127.0.0.1:8000 | -L | llama-server消费（6.72 tok/s实测） |
| 127.0.0.1:18080 | -R | 操作端监视页server.js反投到服务端供消费端-L访问 |

消费端：本地隧道脚本（-L 18080/18008）＋监视台脚本＋桌面快捷方式；专用key（公钥预置于服务端操作员账户authorized_keys）。

## 内部协作组件（不在本仓范围）

部署中另有Matrix↔外部Markdown房间的双向桥、以及服务端长轮询监控组件等协作设施，属内部协作层，细节不在本仓范围。

## 密码与token纪律

密码/token只存本地600权限文件，**不进任何文档、房间、聊天记录与仓库**。操作员首登密码定向交付并建议改密。
