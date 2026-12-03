import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters,
    ContextTypes,
)
from telegram.request import HTTPXRequest
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from pathlib import Path

# پاکسازی پروکسی‌های محیطی
for _k in (
    "ALL_PROXY",
    "all_proxy",
    "HTTP_PROXY",
    "http_proxy",
    "HTTPS_PROXY",
    "https_proxy",
):
    os.environ.pop(_k, None)

logging.basicConfig(
    format="%(asctime)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

TELEGRAM_BOT_TOKEN = ""

PDF_DIR = Path(__file__).parent / "invoices"
PDF_DIR.mkdir(exist_ok=True)


def generate_professional_pdf(invoice_data):
    pdf_path = PDF_DIR / f"Invoice_{invoice_data['id']}.pdf"
    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=letter,
        rightMargin=30,
        leftMargin=30,
        topMargin=30,
        bottomMargin=30,
    )
    elements = []
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "TitleStyle",
        parent=styles["Heading1"],
        fontSize=18,
        textColor=colors.HexColor("#1a365d"),
        alignment=1,
        spaceAfter=15,
    )
    normal_style = ParagraphStyle(
        "NormalStyle",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#333333"),
        alignment=2,
    )

    elements.append(Paragraph("<b>فاکتور رسمی فروش و خدمات حسابداری</b>", title_style))
    elements.append(
        Paragraph(
            f"<b>شماره فاکتور:</b> #{invoice_data['id']} | <b>تاریخ:</b> ۱۴۰۵/۰۹/۱۲",
            normal_style,
        )
    )
    elements.append(
        Paragraph(f"<b>مشتری:</b> {invoice_data['customer']}", normal_style)
    )
    elements.append(Spacer(1, 15))

    table_data = [
        ["شرح کالا / خدمات", "تعداد", "قیمت واحد (تومان)", "جمع کل (تومان)"],
        ["نرم‌افزار جامع حسابداری مالی", "۱", "۱۵,۰۰۰,۰۰۰", "۱۵,۰۰۰,۰۰۰"],
        ["پشتیبانی ویژه یک‌ساله و آپدیت", "۱", "۵,۰۰۰,۰۰۰", "۵,۰۰۰,۰۰۰"],
        ["ماژول انبارداری و صدور فاکتور", "۱", "۸,۰۰۰,۰۰۰", "۸,۰۰۰,۰۰۰"],
    ]

    t = Table(table_data, colWidths=[220, 70, 110, 110])
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2b6cb0")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 10),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
                ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#f7fafc")),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e0")),
            ]
        )
    )

    elements.append(t)
    elements.append(Spacer(1, 15))

    summary_text = (
        "<b>مبلغ کل:</b> ۲۸,۰۰۰,۰۰۰ تومان<br/>"
        "<b>تخفیف همکاری:</b> ۳,۰۰۰,۰۰۰ تومان<br/>"
        "<b>مبلغ قابل پرداخت:</b> ۲۵,۰۰۰,۰۰۰ تومان<br/>"
        "<b>وضعیت تسویه:</b> تسویه شده و تایید گردیده است."
    )
    elements.append(Paragraph(summary_text, normal_style))
    doc.build(elements)
    return pdf_path


async def send_main_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [
            InlineKeyboardButton(
                "🧾 ثبت فاکتور فروش هوشمند", callback_data="menu_invoice"
            )
        ],
        [
            InlineKeyboardButton(
                "📊 گزارش جامع مالی و انبار", callback_data="menu_report"
            )
        ],
        [InlineKeyboardButton("🛒 خریداران امروز", callback_data="menu_today_buyers")],
        [InlineKeyboardButton("⚠️ بدهکاران و چک‌ها", callback_data="menu_debts")],
        [
            InlineKeyboardButton(
                "⚙️ وضعیت اتوماسیون و سرور", callback_data="menu_status"
            )
        ],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    welcome_text = (
        "💼 سیستم پیشرفته هوش مالی و حسابداری (نسخه سازمانی)\n\n"
        "به پنل مدیریت یکپارچه خوش آمدید. لطفاً گزینه مورد نظر خود را از منوی زیر انتخاب کنید:"
    )

    if update.callback_query:
        await update.callback_query.message.edit_text(
            welcome_text, reply_markup=reply_markup, parse_mode="Markdown"
        )
    elif update.message:
        await update.message.reply_text(
            welcome_text, reply_markup=reply_markup, parse_mode="Markdown"
        )


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    back_keyboard = InlineKeyboardMarkup(
        [[InlineKeyboardButton("🔙 بازگشت به منوی اصلی", callback_data="back_home")]]
    )

    if data == "menu_invoice":
        invoice_format_keyboard = [
            [
                InlineKeyboardButton(
                    "📄 ساخت فاکتور PDF جدولی (رسمی)", callback_data="gen_pdf_invoice"
                )
            ],
            [
                InlineKeyboardButton(
                    "📝 ارسال فاکتور به صورت متن تلگرامی",
                    callback_data="gen_text_invoice",
                )
            ],
            [InlineKeyboardButton("🔙 بازگشت", callback_data="back_home")],
        ]
        await query.message.edit_text(
            "🧾 بخش صدور فاکتور هوشمند\n\nلطفاً نوع خروجی فاکتور مورد نظر خود را انتخاب کنید:",
            reply_markup=InlineKeyboardMarkup(invoice_format_keyboard),
            parse_mode="Markdown",
        )
    elif data == "gen_pdf_invoice":
        await query.message.edit_text(
            "⏳ در حال پردازش و ساخت فاکتور رسمی PDF جدولی..."
        )
        invoice_data = {"id": 1405, "customer": "شرکت تجارت الکترونیک نوین پردازش"}
        pdf_file = generate_professional_pdf(invoice_data)
        await context.bot.send_document(
            chat_id=query.message.chat_id,
            document=open(pdf_file, "rb"),
            filename=f"Official_Invoice_{invoice_data['id']}.pdf",
            caption="✅ فاکتور رسمی PDF با جدول اقلام و جزئیات کامل صادر شد.",
        )
        await query.message.reply_text(
            "جهت بازگشت به منوی اصلی روی دکمه زیر کلیک کنید:",
            reply_markup=back_keyboard,
        )
    elif data == "gen_text_invoice":
        text_invoice = (
            "🧾 فاکتور فروش آنی (متنی)\n------------------------------------\n"
            "• شماره فاکتور: #1405\n• نام خریدار: شرکت تجارت الکترونیک نوین پردازش\n"
            "• شرح خدمات: نرم‌افزار جامع حسابداری + پشتیبانی\n"
            "• مبلغ کل: ۲۵,۰۰۰,۰۰۰ تومان\n• وضعیت: پرداخت شده ✅\n------------------------------------\n"
            "با تشکر از حسن انتخاب شما."
        )
        await query.message.edit_text(
            text_invoice, reply_markup=back_keyboard, parse_mode="Markdown"
        )
    elif data == "menu_report":
        await query.message.edit_text(
            "📊 گزارش جامع مالی، فروش و انبارداری...",
            reply_markup=back_keyboard,
            parse_mode="Markdown",
        )
    elif data == "menu_today_buyers":
        await query.message.edit_text(
            "🛒 لیست خریداران امروز...",
            reply_markup=back_keyboard,
            parse_mode="Markdown",
        )
    elif data == "menu_debts":
        await query.message.edit_text(
            "⚠️ مدیریت بدهکاران...", reply_markup=back_keyboard, parse_mode="Markdown"
        )
    elif data == "menu_status":
        await query.message.edit_text(
            "⚙️ وضعیت سرور: متصل و پایدار ✅",
            reply_markup=back_keyboard,
            parse_mode="Markdown",
        )
    elif data == "back_home":
        await send_main_menu(update, context)


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text:
        return
    # با ارسال هر پیام متنی، منوی اصلی ارسال شود
    await send_main_menu(update, context)


def main():
    print(">>> ربات در حال اجراست...")
    request_client = HTTPXRequest(connect_timeout=30.0, read_timeout=30.0)
    application = (
        Application.builder().token(TELEGRAM_BOT_TOKEN).request(request_client).build()
    )

    # ثبت هندلرها
    application.add_handler(CommandHandler("start", send_main_menu))
    application.add_handler(CallbackQueryHandler(button_handler))
    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text)
    )

    # پاک کردن آپدیت‌های معلق قبلی برای جلوگیری از ارورهای احتمالی صف
    application.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
