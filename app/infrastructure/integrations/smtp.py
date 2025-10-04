"""
SMTP email service for sending order confirmations and notifications.
"""
from typing import List, Optional
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from app.core.config import settings


class SMTPService:
    """Service for sending emails via SMTP."""
    
    def __init__(self):
        self.smtp_host = getattr(settings, 'smtp_host', 'smtp.gmail.com')
        self.smtp_port = getattr(settings, 'smtp_port', 587)
        self.smtp_user = getattr(settings, 'smtp_user', '')
        self.smtp_password = getattr(settings, 'smtp_password', '')
        self.smtp_from = getattr(settings, 'smtp_from', 'noreply@furshop.ru')
    
    def send_email(
        self,
        to_email: str,
        subject: str,
        body_html: str,
        body_text: Optional[str] = None
    ) -> bool:
        """
        Send email via SMTP.
        
        Args:
            to_email: Recipient email
            subject: Email subject
            body_html: HTML email body
            body_text: Plain text email body (fallback)
        
        Returns:
            True if sent successfully, False otherwise
        """
        if not self.smtp_user or not self.smtp_password:
            print(f"\n{'='*60}")
            print(f"📧 MOCK EMAIL SENT")
            print(f"{'='*60}")
            print(f"To: {to_email}")
            print(f"Subject: {subject}")
            print(f"Body:\n{body_text or body_html[:200]}...")
            print(f"{'='*60}\n")
            return True
        
        try:
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = self.smtp_from
            msg['To'] = to_email
            
            if body_text:
                part1 = MIMEText(body_text, 'plain', 'utf-8')
                msg.attach(part1)
            
            part2 = MIMEText(body_html, 'html', 'utf-8')
            msg.attach(part2)
            
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)
            
            return True
            
        except smtplib.SMTPAuthenticationError as e:
            print(f"Email sending error: SMTP Authentication failed. Check your SMTP_USER and SMTP_PASSWORD. Error: {e}")
            return False
        except ConnectionRefusedError:
            print(f"Email sending error: Connection refused. Check your SMTP_HOST and SMTP_PORT.")
            return False
        except Exception as e:
            print(f"Email sending error: {e}")
            return False
    
    def send_order_confirmation(
        self,
        to_email: str,
        order_number: str,
        total_amount: float,
        items: List[dict]
    ) -> bool:
        """Send order confirmation email."""
        items_html = "<ul>"
        for item in items:
            items_html += f"<li>{item['product_name']} x {item['quantity']} - {item['subtotal']} ₽</li>"
        items_html += "</ul>"
        
        html = f"""
        <html>
            <head>
                <style>
                    body {{ font-family: Arial, sans-serif; }}
                    .header {{ background-color: #2c3e50; color: white; padding: 20px; text-align: center; }}
                    .content {{ padding: 20px; }}
                    .order-info {{ background-color: #f8f9fa; padding: 15px; margin: 20px 0; border-radius: 5px; }}
                    .total {{ font-size: 24px; font-weight: bold; color: #2c3e50; }}
                    .footer {{ background-color: #ecf0f1; padding: 15px; text-align: center; color: #7f8c8d; margin-top: 20px; }}
                </style>
            </head>
            <body>
                <div class="header">
                    <h1>🎉 Ваш заказ подтвержден!</h1>
                </div>
                <div class="content">
                    <p>Здравствуйте!</p>
                    <p>Спасибо за ваш заказ в интернет-магазине "Меха и шубы".</p>
                    
                    <div class="order-info">
                        <h2>Информация о заказе</h2>
                        <p><strong>Номер заказа:</strong> {order_number}</p>
                        <p><strong>Состав заказа:</strong></p>
                        {items_html}
                        <p class="total">Итого: {total_amount} ₽</p>
                    </div>
                    
                    <p>Мы начали обработку вашего заказа. В ближайшее время с вами свяжется наш менеджер для уточнения деталей доставки.</p>
                    
                    <p>С уважением,<br>Команда "Меха и шубы"</p>
                </div>
                <div class="footer">
                    <p>Это автоматическое письмо. Пожалуйста, не отвечайте на него.</p>
                    <p>© 2024 Меха и шубы. Все права защищены.</p>
                </div>
            </body>
        </html>
        """
        
        text = f"""
        Ваш заказ подтвержден!
        
        Номер заказа: {order_number}
        Итого: {total_amount} ₽
        
        Мы начали обработку вашего заказа.
        
        С уважением,
        Команда "Меха и шубы"
        """
        
        return self.send_email(
            to_email=to_email,
            subject=f"Заказ {order_number} подтвержден",
            body_html=html,
            body_text=text
        )
    
    def send_welcome_email(self, to_email: str, username: str) -> bool:
        """Send welcome email to new user."""
        html = f"""
        <html>
            <body style="font-family: Arial, sans-serif;">
                <div style="background-color: #2c3e50; color: white; padding: 20px; text-align: center;">
                    <h1>Добро пожаловать!</h1>
                </div>
                <div style="padding: 20px;">
                    <p>Здравствуйте, {username}!</p>
                    <p>Спасибо за регистрацию в интернет-магазине "Меха и шубы".</p>
                    <p>Теперь вы можете:</p>
                    <ul>
                        <li>Просматривать каталог премиальных меховых изделий</li>
                        <li>Добавлять товары в корзину</li>
                        <li>Оформлять заказы с доставкой</li>
                        <li>Получать персональные рекомендации</li>
                    </ul>
                    <p>Приятных покупок!</p>
                    <p>С уважением,<br>Команда "Меха и шубы"</p>
                </div>
            </body>
        </html>
        """
        
        return self.send_email(
            to_email=to_email,
            subject="Добро пожаловать в Меха и шубы!",
            body_html=html
        )


smtp_service = SMTPService()