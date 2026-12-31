# German Legal OSINT · 德国法律情报

Independent, open-source research toolkit for German and EU legal information. Connect AI assistants and agent harnesses to public legal sources through MCP, a reusable Agent Skill, or a zero-dependency Python CLI. No server deployment, API key, or bundled legal database is required for public anonymous retrieval.

This is **not** the official Open Legal Data plugin and is not affiliated with any employer or regulator.

## Quick start

### 1. Native MCP (recommended)

Connect a compatible MCP client to the upstream Streamable HTTP endpoint:

```text
https://de.openlegaldata.io/mcp
```

For clients using an `mcpServers` JSON configuration, adapt the following to the client’s documentation:

```json
{
  "mcpServers": {
    "open-legal-data": {
      "url": "https://de.openlegaldata.io/mcp"
    }
  }
}
```

Example for Claude Code (upstream-documented):

```bash
claude mcp add --transport http open-legal-data https://de.openlegaldata.io/mcp
```

Other MCP-capable clients may use their own configuration format or connection UI. Optional upstream account OAuth and rate limits vary by host; follow [upstream instructions](https://de.openlegaldata.io/pages/api/). Discover tools and their input schema at runtime. Do not assume every client supports every capability.

### 2. Agent Skill / plugin

Clone the repository:

```bash
git clone https://github.com/pesyou-droid/german-legal-osint.git
cd german-legal-osint
```

For an Agent Skill-compatible host, make the folder `skills/legal-intelligence/` available to the assistant using that host's documented skill-loading mechanism. Agents without a skill loader can read [AGENTS.md](AGENTS.md) and [SKILL.md](skills/legal-intelligence/SKILL.md) as ordinary instructions. The skill is designed to work across assistants and harnesses; no model-specific API is required.

Plugin-aware hosts may use `plugin.json`, `mcp.json`, or the legacy `.codex-plugin/plugin.json` and `.mcp.json` configuration if supported. Import and OAuth behaviour depend on the host. This repository does not guarantee installation in every client.

### 3. Read-only CLI (Python 3.10+)

No third-party packages required.

```bash
python3 skills/legal-intelligence/scripts/legal_sources.py oldp --list
python3 skills/legal-intelligence/scripts/legal_sources.py oldp --tool get_platform_info
python3 skills/legal-intelligence/scripts/legal_sources.py oldp --tool search_cases --args '{"query":"Arbeitnehmerüberlassung","limit":5}'
python3 skills/legal-intelligence/scripts/legal_sources.py cellar --query 'SELECT ?work WHERE { ?work a <http://publications.europa.eu/ontology/cdm#work> } LIMIT 5'
```

Use tool discovery before other queries. Outputs are JSON on stdout; errors return a nonzero exit status. The CLI intentionally allows only named read-only Open Legal Data tools and bounded, non-federated SELECT/ASK for CELLAR. It never prompts for or stores credentials.

## 中文使用指南

- 详细说明：[中文使用说明书](skills/legal-intelligence/references/zh-CN-user-guide.md)
- 在支持 MCP 的 Agent 中添加上面的官方接口；或者直接让 Agent 加载 Skill。
- 需要命令行时，使用上述 Python 命令。可查询德国法律、判例、引用关系、法院及数据库统计，并通过欧盟 CELLAR 查询公开元数据。
- 例如：“查询德国关于员工 GPS 定位的判例，列明法院、案号、裁判日期及官方原文，区分与当前事实的相关程度。”
- 不把查不到的案例当作不存在；重要法律结论须核对德国联邦、州、欧盟官方来源。
- 免费匿名访问有限额；遵循 [官方最新规定](https://de.openlegaldata.io/pages/api/)。不自动购买额度，不绕过限制。

## Primary sources and limitations

Use [official German statutes](https://www.gesetze-im-internet.de/), [published German court decisions](https://www.rechtsprechung-im-internet.de/), [EUR-Lex](https://eur-lex.europa.eu/), [CURIA](https://curia.europa.eu/) and the relevant regulator. Open Legal Data is a discovery source, not a governmental legal authority. Its coverage and indexing may be incomplete. Never send unnecessary personal, confidential, or credential data to public endpoints. This project is research tooling, not legal advice.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

Offline tests mock external responses. Live retrieval requires network access and upstream availability. Host-specific installation and OAuth are not covered by these tests.

## Licence

Original project materials: [MIT](LICENSE). Third-party data and services are separately licensed; see [NOTICE](NOTICE.md). No upstream database is copied into this repository.
