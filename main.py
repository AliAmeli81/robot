"""نقطه‌ی ورود ربات اتوماسیون رزرو غذای سماد.

اجرای این فایل، کل جریان را شروع می‌کند:
  1) بارگذاری تنظیمات
  2) راه‌اندازی لاگر
  3) اجرای ربات
  4) ارسال ایمیل هشدار در صورت نیاز
  5) خروج با کد مناسب (برای زمان‌بندی‌گر ویندوز)
"""

from __future__ import annotations

import sys

from src.config import load_config
from src.food_bot import FoodReservationBot
from src.logger_setup import setup_logger
from src.notifier import send_alert


def _build_summary_email(summary) -> tuple[str, str]:
    """ساخت موضوع و متن ایمیل بر اساس خلاصه‌ی اجرا."""

    lines = ["گزارش اجرای ربات رزرو غذای سماد", "=" * 40, ""]

    if summary.error:
        lines.append(f"خطا: {summary.error}")
        lines.append("")

    lines.append(f"ورود موفق: {'بله' if summary.login_ok else 'خیر'}")
    lines.append(f"تعداد وعده‌های موفق: {summary.successful_count}")
    lines.append("")

    lines.append("جزئیات وعده‌ها:")
    for m in summary.meals:
        status = "✓" if m.success else "✗"
        detail = f"  {status} {m.day}/{m.meal}: {m.food_name or m.error}"
        lines.append(detail)

    lines.append("")
    lines.append(f"موجودی کیف پول: {summary.wallet_balance}")
    lines.append(f"مجموع قابل پرداخت: {summary.total_cost}")
    lines.append(f"پرداخت انجام شد: {'بله' if summary.payment_done else 'خیر'}")

    # تعیین موضوع
    if not summary.login_ok:
        subject = "[سماد] ⚠️ خطا در ورود به سامانه"
    elif summary.successful_count == 0:
        subject = "[سماد] ⚠️ هیچ وعده‌ای رزرو نشد"
    elif summary.insufficient_balance:
        subject = "[سماد] ⚠️ موجودی کیف پول کافی نیست - نیاز به شارژ"
    elif not summary.payment_done:
        subject = "[سماد] ⚠️ پرداخت انجام نشد"
    else:
        subject = "[سماد] ✓ رزرو غذا با موفقیت انجام شد"

    return subject, "\n".join(lines)


def _needs_alert(summary) -> bool:
    """آیا باید ایمیل هشدار فرستاده شود؟

    در این موارد ایمیل می‌زنیم:
      - ورود ناموفق
      - خطای کلی
      - هیچ وعده‌ای رزرو نشد
      - موجودی کافی نبود
      - پرداخت انجام نشد
    در حالت موفقِ کامل، ایمیل نمی‌فرستیم (مگر اینکه بخواهید).
    """

    if summary.error:
        return True
    if not summary.login_ok:
        return True
    if summary.successful_count == 0:
        return True
    if summary.insufficient_balance:
        return True
    if not summary.payment_done:
        return True
    return False


def main() -> int:
    """تابع اصلی؛ کد خروج به‌صورت int برمی‌گردد."""

    # 1) بارگذاری تنظیمات
    try:
        cfg = load_config()
    except Exception as exc:  # noqa: BLE001
        # اگر حتی لاگر هم نباشد، فقط چاپ می‌کنیم
        print(f"خطا در بارگذاری تنظیمات: {exc}", file=sys.stderr)
        return 2

    # 2) راه‌اندازی لاگر
    logger = setup_logger(cfg.app.log_dir)
    logger.info("=" * 50)
    logger.info("شروع اجرای ربات رزرو غذای سماد")

    # 3) اجرای ربات
    bot = FoodReservationBot(cfg)
    summary = bot.run()

    logger.info("اجرای ربات پایان یافت.")
    logger.info(
        "خلاصه: ورود=%s، وعده‌های موفق=%s، موجودی=%s، هزینه=%s، پرداخت=%s",
        summary.login_ok, summary.successful_count,
        summary.wallet_balance, summary.total_cost, summary.payment_done,
    )

    # 4) ارسال هشدار در صورت نیاز
    if _needs_alert(summary):
        subject, body = _build_summary_email(summary)
        logger.warning("ارسال ایمیل هشدار: %s", subject)
        send_alert(cfg.smtp, subject, body)
    else:
        logger.info("همه چیز موفق بود؛ نیازی به ایمیل هشدار نیست.")

    # 5) کد خروج
    return 0 if (summary.payment_done or summary.successful_count > 0) else 1


if __name__ == "__main__":
    raise SystemExit(main())
