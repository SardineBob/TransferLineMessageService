# LINE Message Transfer Service

接收外部請求並轉發訊息到 LINE 用戶的服務。

## 功能

- **POST /send** - 發送訊息給指定 LINE 用戶
- **POST /webhook** - LINE Webhook callback（用於 channel 驗證）
- **GET /** - 健康檢查
- **GET /docs** - Swagger API 文件

## 安裝

```bash
pip install -r requirements.txt
```

## 設定

1. 複製環境變數範例檔：
   ```bash
   cp .env.example .env
   ```

2. 編輯 `.env`，填入 LINE credentials：
   ```
   LINE_CHANNEL_ACCESS_TOKEN=your_token
   LINE_CHANNEL_SECRET=your_secret
   ```

   從 [LINE Developers Console](https://developers.line.biz/console/) 取得：
   - **Channel Access Token**: Messaging API 頁籤 → Issue
   - **Channel Secret**: Basic settings 頁籤

## 啟動

```bash
python app.py
```

服務啟動於 `http://localhost:8000`

## API 使用

### 發送訊息

```bash
curl -X POST http://localhost:8000/send \
  -H "Content-Type: application/json" \
  -d '{"user_id": "U1234...", "message": "Hello!"}'
```

**Request Body:**
| 欄位 | 類型 | 說明 |
|------|------|------|
| user_id | string | LINE 用戶 ID（U 開頭，33 字元） |
| message | string | 訊息內容 |

**Response:**
```json
{
  "success": true,
  "message": "Message sent to user U1234..."
}
```

## Docker 部署

```bash
docker build -t line-message-service .
docker run -p 8000:8000 --env-file .env line-message-service
```

## LINE Webhook 設定

LINE Messaging API 需要 HTTPS webhook URL。選擇以下方式之一：

| 方式 | 適用情境 |
|------|----------|
| ngrok | 本地開發測試 |
| Cloudflare Tunnel | 免費、不需公網 IP |
| Render / Railway | 正式部署（自動 HTTPS） |

設定步驟：
1. 取得公開 HTTPS URL
2. 在 LINE Developers Console → Messaging API → Webhook URL 填入：
   ```
   https://your-domain.com/webhook
   ```
3. 開啟 "Use webhook"

## 注意事項

- 用戶必須先加入你的 LINE Official Account 為好友，才能收到 Push Message
- Channel Access Token 請妥善保管，勿外洩
