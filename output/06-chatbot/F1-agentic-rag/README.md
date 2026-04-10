# F1. チャットbot — Agentic RAG

質問を自律的に分解し、複数ソース（社内DB / Web / PDF / Notion）を巡回して根拠引用付きで日本語回答する最新型エージェントRAG。

## 特徴（従来RAGとの違い）
| 項目 | 従来RAG | **Agentic RAG** |
|---|---|---|
| 検索 | 1回 | 自己分解して複数回 |
| ソース | 単一ベクトルDB | 複数ソース横断 |
| 引用 | チャンク表示 | 根拠リンク付き |
| 失敗時 | 「分かりません」 | 別ルートで再試行 |

## アーキテクチャ
```
質問 → Grok(Planner) → [DB検索 / Web検索 / PDF検索] → Grok(Reasoner) → 日本語回答+引用
                ↑                                            ↓
                └────── 再検索が必要なら Planner へ戻る ──┘
```

## 技術スタック
- pgvector (Supabase)
- Grok API (Tool use)
- LangGraph 風のステート管理（自前実装）
- PDFローダー: unstructured + PyMuPDF

## UI
- フロント: Next.js (日本語UI)
- バックエンド: FastAPI
- 後にLINE Botとも接続可能（G1経由）
