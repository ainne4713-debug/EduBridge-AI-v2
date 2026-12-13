# EduBridge AI 2.0

以興趣測驗與二次函數為主題的繁體中文學習平台。學生可操作曲線、練習判斷交點、查詢講義，再查看自己的練習紀錄。

![函數實驗室](docs/images/lab.png)

[期末專案報告](docs/REPORT.md) · [實測紀錄](docs/evidence/browser.txt) · [模型輸出](docs/evidence/model-raw.json)

## 在本機開發

使用 Python 3.11、Node.js 24 與 npm。以下指令供 Windows PowerShell 使用。從儲存庫根目錄開兩個終端機。

**後端**

```powershell
Set-Location backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8136
```

**前端**

```powershell
Set-Location frontend
npm ci
npm run build
npm start
```

開啟 [本機首頁](http://127.0.0.1:3036/) 或 [API 文件](http://127.0.0.1:8136/docs)。開發模式可用 `npm run dev` 代替建置及啟動。前端為靜態匯出，正式檔在 `frontend/out`。未設定模型也能查詢講義、繪圖和練習。

## 用本機模型重現實驗

本次使用 [Qwen2.5-0.5B-Instruct Q4_K_M](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF) 與 [llama.cpp b13171](https://github.com/ggml-org/llama.cpp/releases/tag/b13171)。模型與執行檔不放進 Git。將 llama-server 加入 PATH，在模型目錄分兩個終端機執行以下指令，各自只監聽本機。

```powershell
llama-server -m qwen2.5-0.5b-instruct-q4_k_m.gguf --host 127.0.0.1 --port 8137 -c 4096 -np 1 -t 4
llama-server -m qwen2.5-0.5b-instruct-q4_k_m.gguf --host 127.0.0.1 --port 8138 -c 4096 -np 1 -t 4 --embedding --pooling mean
```

在 backend 複製 `.env.example` 為 `.env`，取消 TUTOR_URL、TUTOR_MODEL、EMBED_URL 和 EMBED_MODEL 的註解，啟動 uvicorn 時加上 `--env-file .env`。本機服務僅供個人開發，展示後關閉。切勿對外暴露模型連接埠。外部模型服務會收到提問和教材，使用前須評估隱私和費用。TUTOR_KEY 僅供後端，向量端點目前預期使用受隔離的本機服務。

## 資料與邊界

- Next.js 靜態頁面使用 `NEXT_PUBLIC_API_URL` 指向後端，預設為 http://127.0.0.1:8136。不要加尾端斜線。前端環境變數不可放金鑰。
- SQLAlchemy 預設建立新 SQLite 檔 `studio.db`。舊資料表缺少 owner 欄位，請勿直接混用。前端透過隨機識別碼 X-Student 區分紀錄，資料庫只存該碼的 SHA-256。側錄或複製此碼可存取該份紀錄，清除網站資料後則無法由原瀏覽器取回。請用虛構測驗答案展示。
- `/api/studio/curve` 與 `/api/studio/ask` 接受整數 a、b、c。後者再帶 question 與 level。教材、檢索權重與三階段提示見 [studio.py](backend/app/studio.py)。其餘個人紀錄及教材目錄請經前端存取。
- 小雞解題公開介面限簡短的 x 多項式與微分。沿用原版數學求解器與驗算器，停用外部供應商自動呼叫、LINE、背景爬蟲與未授權的目錄寫入。資源和活動來自內建範例，外部網址與時效未逐條確認。

## 部署準備

1. [Render Blueprint](https://render.com/docs/blueprint-spec) 使用根目錄 render.yaml，後端根目錄為 backend。CORS_ORIGINS 只填允許的前端來源，含 https，無路徑。健康檢查為 /health。
2. [Vercel 專案設定](https://vercel.com/docs/project-configuration/vercel-json) 使用 frontend 為根目錄、Other 為框架，套用 vercel.json。在建置前設定 NEXT_PUBLIC_API_URL 為 Render 的 HTTPS 網址。確認正式網域後再核對後端 CORS。
3. 目前設定適用短期展示。[Render 預設檔案系統](https://render.com/docs/disks) 無法保證 SQLite 在重啟或重新部署後保存。正式使用前須另規劃持久化、登入、限流、備份及刪除流程。公開設定預設未啟用模型，雲端無法直接連到展示電腦的 localhost。
4. 驗收順序為 /health、資源清單、二次函數、隨堂作答、學習紀錄、教材來源。模型服務應有存取管制和額度限制後再接入。未進行雲端部署，實際方案及費用須在建立服務前確認。

## 發布狀態

僅在本機整理，尚未選定授權條款。公開前請確認原始碼、角色與教材的使用權，並選擇授權。勿上傳原始 ZIP、資料庫、.env、使用者紀錄或模型檔。

## 瀏覽器回歸測試

在獨立測試資料庫啟動前後端，使用預設連接埠。安裝 Chrome，從根目錄執行以下指令。測試會提交一份合成問卷與一筆練習，在 artifacts 輸出新的截圖和回應。未設定模型時會檢查教材來源，設定模型後才有三階段回答。

```powershell
npm install --prefix checks --no-save playwright-core@1.66.0
node checks/browser.cjs
```
