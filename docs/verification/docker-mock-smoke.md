# Verification: Docker mock-mode run

Date: 2026-12-06
Environment: Windows 11, Docker Desktop 29.8.2 (Linux engine), Compose v5.6.0

This run verifies the released GHCR images and the one-command workflow on a
clean test project. No real LLM key is used; the backend runs with
`ALLOW_MOCK_LLM=true`.

## Images

Anonymous pulls from GHCR succeeded. Digests observed:

| Image | Digest | Size |
|---|---|---:|
| `ghcr.io/t-rresa/coracommit-backend:2.1.0` | `sha256:3014f5b78c9bf647b16e10f12fa29b521e25250fbe799881c68a9ea1d04036fb` | 3.42 GB |
| `ghcr.io/t-rresa/coracommit-node:2.1.0` | `sha256:7572d752833591ad592b0fe9a75df01948215075032874163e6a3f75be2854b5` | 236 MB |
| `mysql:8.0` | `sha256:7dcddc01f13bab2f15cde676d44d01f61fc9f99fe7785e86196dfc07d358ae2b` | 799 MB |
| `redis:7-alpine` | `sha256:7f7d30b7fdd09467bac58198a1f166dd69789d348d4fe859cccb20e0cf287fbe` | 39.6 MB |

## Start

```bash
docker compose --env-file .env.smoke -f docker-compose.release.yml pull
docker compose --env-file .env.smoke -f docker-compose.release.yml up -d
```

Host ports were overridden to avoid a local MySQL: retrieval 18000,
evaluation 18001, node API 13001, MySQL 13306, Redis 16379.

Two issues were found and fixed in this revision:

1. MySQL's official image creates `root@localhost` only, so the node
   containers could not connect. Both compose files now set
   `MYSQL_ROOT_HOST=%`.
2. The MySQL healthcheck used a socket connection, which succeeds during the
   temporary initialization server before TCP port 3306 is available. The
   check now uses `mysqladmin ping -h 127.0.0.1 --protocol=TCP`, and `db-init`
   retries up to 30 times.

Final status:

```text
auto_gen_msg_node_api      Up
auto_gen_msg_node_worker   Up
auto_gen_msg_db_init       Exited (0)
auto_gen_msg_mysql         Up (healthy)
auto_gen_msg_retrieval     Up (healthy)
auto_gen_msg_evaluation    Up (healthy)
auto_gen_msg_redis         Up (healthy)
```

## End-to-end smoke

```text
== health ==
OK   retrieval backend
OK   evaluation backend
OK   node api
== retrieval ==
OK   similarity-search
== generation (mock) ==
OK   generation returned a mock suggestion
== feedback ==
OK   feedback saved
== leaderboard ==
OK   leaderboard endpoint responded

Mock-mode end-to-end smoke test passed.
```

## GitHub Release

`https://api.github.com/repos/T-rresa/CoRaCommit/releases/latest` returns
`v2.1.0`. The three assets are downloadable. Downloaded SHA-256 values match
the published `checksums.txt`.

The published `v2.1.0` assets predate this revision, and their `checksums.txt`
contains GitHub Actions absolute paths. Both are corrected by
`scripts/package_release.sh` and `scripts/verify_release.py`; the release must
be rebuilt and re-uploaded before resubmission.