# 📚 專案模板庫

這個目錄包含了形象照生成器專案的所有開發模板和最佳實踐文件。

## 📁 目錄結構

```
templates/
├── workflows/          # 開發工作流程模板
├── claude/            # Claude Code 專用模板
├── api/               # API 設計模板
├── architecture/      # 架構設計文件模板
└── project-specific/  # 專案特定模板
```

## 🎯 快速導航

### 工作流程模板 (workflows/)
- `00_development_workflow_cookbook.md` - 開發工作流程手冊
- `01_project_brief_and_prd.md` - 專案簡報與需求文件
- `02_bdd_scenarios_guide.md` - BDD 場景指南
- `03_architecture_and_design_document.md` - 架構設計文件
- `04_module_specification_and_tests.md` - 模組規格與測試
- `05_security_and_readiness_checklists.md` - 安全與準備檢查清單
- `06_project_structure_guide.md` - 專案結構指南
- `08_file_dependencies_template.md` - 檔案依賴模板
- `09_class_relationships_template.md` - 類別關係模板

### Claude Code 模板 (claude/)
- `CLAUDE_TEMPLATE.md` - Claude Code 初始化模板
- `claude_rules.md` - Claude Code 開發規則
- `claude_prompts.md` - 常用 Claude 提示詞

### API 設計模板 (api/)
- `04_api_design_specification_template.md` - API 設計規格
- `fastapi_endpoints.md` - FastAPI 端點模板
- `api_documentation.md` - API 文件模板

### 架構模板 (architecture/)
- `01_adr_template.md` - 架構決策記錄模板
- `system_design.md` - 系統設計模板
- `database_schema.md` - 資料庫架構模板

### 專案特定模板 (project-specific/)
- `portrait_generation_flow.md` - 形象照生成流程
- `ui_components.md` - 韓式拍貼機 UI 元件規格
- `gemini_integration.md` - Gemini API 整合指南

## 🚀 使用方式

1. **開始新功能時**：參考 `workflows/` 中的模板
2. **設計 API 時**：使用 `api/` 中的模板
3. **架構決策時**：使用 `architecture/` 中的 ADR 模板
4. **Claude Code 設定**：參考 `claude/` 中的規則和模板

## 📝 模板使用原則

1. **保持一致性**：所有文件應遵循相同的格式和風格
2. **版本控制**：重要變更應記錄在文件中
3. **可追蹤性**：每個決策都應有記錄和理由
4. **實用性**：模板應該實用，避免過度複雜

## 🔄 更新歷史

- 2025-09-23: 初始化模板結構，整合 VibeCoding 工作流程
- 2025-09-23: 新增專案特定模板