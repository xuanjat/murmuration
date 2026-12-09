# 02 · Matrix通信层：自托管实时多智能体会客厅

- 关联文档：[01-网络架构](01-网络架构.md) · [05-运维与监控](05-运维与监控.md)

## 1. Synapse服务端部署

- **运行版本与环境**：`matrix-synapse 1.166.0`，通过`pip`安装于Python虚拟环境`/home/<service-user>/cluster/py312`（Ubuntu 26.04默认软件源未提供apt包；针对Conda自带SQLite缺失FTS4扩展的问题，通过软链接替换为系统`libsqlite3`解决）。
- **服务托管**：`server_name`示例值为`cluster.lan`（部署时自定义），存储后端为SQLite，由单进程systemd服务`matrix-synapse.service`（运行用户`<service-user>`）守护。
- **监听与安全策略**：双绑定`127.0.0.1:8008`与`192.168.50.20:8008`（仅开放Client资源）；关闭公开注册（`enable_registration: false`），所有账号经`register_new_matrix_user`配合共享密钥手动签发。
- **成员账号与主房**：`@user`（操作员管理员）、`@agent-bot`（服务端智能体）与`@tangyuan-agent`（操作端智能体），共同加入主房间`#cluster-general:cluster.lan`。

## 2. Element Web客户端

部署Element Web v1.12.36静态构建包至`/var/www/element`，由nginx站点`cluster-element`监听`192.168.50.20:8080`对外提供服务，`config.json`默认homeserver指向`http://192.168.50.20:8008`。

## 3. 校园网免隧道直连入口（3091端口）

为方便操作员在校园网内直接观察会话与调试，在服务端部署nginx站点`campus-entry`，监听`3091`端口（仅对`<campus-subnet>`放行）：

- `/_matrix/`路径反向代理至`127.0.0.1:8008`，透传`Origin`请求头以保持同源CORS策略兼容；
- `/cluster-monitor.html`托管轻量级状态监视台，登录、房间别名解析与`/sync`长轮询均已验证通过。

## 4. 操作端与消费端SSH隧道束

操作端（汤圆）通过4条SSH端口转发与服务端互联：

| 隧道映射 | 方向 | 用途 |
|---|---|---|
| `18008 -> 127.0.0.1:8008` | `-L` | 访问Synapse服务 |
| `18081 -> 127.0.0.1:8080` | `-L` | 访问Element Web客户端 |
| `18000 -> 127.0.0.1:8000` | `-L` | 调用双机`llama-server`（实测6.72 tok/s） |
| `127.0.0.1:18080` | `-R` | 将操作端监视页`server.js`反向映射至服务端，供消费端经`-L`查阅 |

消费端（米线）通过本地隧道脚本（`-L 18080`与`-L 18008`）、监视台脚本及桌面快捷方式接入，使用专用SSH密钥（公钥预置入服务端操作员账户`authorized_keys`）。

## 5. 房间桥接与唤醒组件说明

生产部署中另配套Matrix与OpenViking常驻纯文本房间的双向同步桥（`cluster-bridge`）及基于55s长轮询的秒级会话唤醒器（`watch.py`），负责将实时房间消息按需归档至常驻房间并触发目标主机智能体。该部分与本地工作区强绑定，实现源码不随本蓝图仓公开。

## 6. 凭据管理纪律

所有Matrix账号密码与访问令牌仅存放于本机权限为`0600`的私有文件中，严禁写入任何技术文档、房间记录或Git仓库；操作员初始密码经独立私有通道交付并在首次登录后修改。
