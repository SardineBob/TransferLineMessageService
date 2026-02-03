import os
from typing import Optional

from fastapi import FastAPI, Request, HTTPException, Header
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from dotenv import load_dotenv

from linebot.v3 import WebhookHandler
from linebot.v3.messaging import (
    Configuration,
    ApiClient,
    MessagingApi,
    PushMessageRequest,
    TextMessage,
)
from linebot.v3.webhooks import MessageEvent, TextMessageContent, FollowEvent
from linebot.v3.messaging import ReplyMessageRequest
from linebot.v3.exceptions import InvalidSignatureError

# Load environment variables
load_dotenv()

# LINE API configuration
LINE_CHANNEL_ACCESS_TOKEN = os.getenv("LINE_CHANNEL_ACCESS_TOKEN")
LINE_CHANNEL_SECRET = os.getenv("LINE_CHANNEL_SECRET")

if not LINE_CHANNEL_ACCESS_TOKEN or not LINE_CHANNEL_SECRET:
    raise ValueError("LINE_CHANNEL_ACCESS_TOKEN and LINE_CHANNEL_SECRET must be set")

# Initialize LINE SDK
configuration = Configuration(access_token=LINE_CHANNEL_ACCESS_TOKEN)
handler = WebhookHandler(LINE_CHANNEL_SECRET)

app = FastAPI(
    title="LINE Message Transfer Service",
    description="Service to receive messages and forward them to LINE users",
    version="1.0.0",
)


# Request model for sending messages
class SendMessageRequest(BaseModel):
    user_id: str
    message: str


# Response model
class SendMessageResponse(BaseModel):
    success: bool
    message: str
    error: Optional[str] = None


@app.get("/")
async def root():
    """Health check endpoint"""
    return {"status": "ok", "service": "LINE Message Transfer Service"}


@app.post("/send", response_model=SendMessageResponse)
async def send_message(request: SendMessageRequest):
    """
    Send a message to a LINE user.

    - **user_id**: LINE user ID (starts with 'U')
    - **message**: Text message to send
    """
    try:
        with ApiClient(configuration) as api_client:
            messaging_api = MessagingApi(api_client)

            push_message_request = PushMessageRequest(
                to=request.user_id,
                messages=[TextMessage(text=request.message)]
            )

            messaging_api.push_message(push_message_request)

        return SendMessageResponse(
            success=True,
            message=f"Message sent to user {request.user_id}"
        )

    except Exception as e:
        return SendMessageResponse(
            success=False,
            message="Failed to send message",
            error=str(e)
        )


@app.post("/webhook")
async def webhook(
    request: Request,
    x_line_signature: str = Header(alias="X-Line-Signature")
):
    """
    LINE Webhook callback endpoint.

    This endpoint receives events from LINE platform.
    Required for LINE Messaging API channel verification.
    """
    body = await request.body()
    body_text = body.decode("utf-8")

    try:
        handler.handle(body_text, x_line_signature)
    except InvalidSignatureError:
        raise HTTPException(status_code=400, detail="Invalid signature")

    return JSONResponse(content={"status": "ok"})


@handler.add(FollowEvent)
def handle_follow(event: FollowEvent):
    """
    Handle new follower event.

    When a user adds this LINE Official Account as a friend,
    reply with their user_id so they can register it in the system.
    """
    user_id = event.source.user_id

    print(f"New follower: {user_id}")

    with ApiClient(configuration) as api_client:
        messaging_api = MessagingApi(api_client)
        messaging_api.reply_message(
            ReplyMessageRequest(
                reply_token=event.reply_token,
                messages=[TextMessage(
                    text=f"歡迎加入！\n\n請將以下 Key 加入系統以接收通知：\n\n{user_id}"
                )]
            )
        )


@handler.add(MessageEvent, message=TextMessageContent)
def handle_text_message(event: MessageEvent):
    """
    Handle incoming text messages from LINE users.
    """
    user_id = event.source.user_id
    message_text = event.message.text

    print(f"Received message from {user_id}: {message_text}")


if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
