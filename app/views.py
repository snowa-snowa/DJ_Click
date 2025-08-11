from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from django.conf import settings
import hashlib
import datetime
from django.shortcuts import redirect, get_object_or_404
from app.models import Order


def start_payment(request, order_id):
    # 1. Orderni topish
    order = get_object_or_404(Order, id=order_id)

    # 2. To‘lov sahifasiga redirect qilish
    click_url = f"https://my.click.uz/services/pay?" \
                f"service_id={settings.CLICK_SERVICE_ID}" \
                f"&merchant_id={settings.CLICK_MERCHANT_ID}" \
                f"&amount={order.amount}" \
                f"&transaction_param={order.id}" \
                f"&return_url=https://mysite.uz/success" \
                f"&callback_url=https://mysite.uz/payments/click/"

    return redirect(click_url)


@csrf_exempt
def click_transaction (request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Only POST allowed'}, status=405)

    # 1. So‘rovdan ma’lumotlarni oling
    data = request.POST

    click_trans_id = data.get('click_trans_id')
    service_id = data.get('service_id')
    merchant_trans_id = data.get('merchant_trans_id')
    amount = data.get('amount')
    action = data.get('action')
    sign_string = data.get('sign_string')

    # 2. Tekshirish uchun sign hosil qilish
    check_string = f"{click_trans_id}{service_id}{settings.CLICK_SECRET_KEY}{merchant_trans_id}{amount}{action}"
    generated_sign = hashlib.md5(check_string.encode()).hexdigest()

    if generated_sign != sign_string:
        return JsonResponse({'error': 'Invalid sign_string'}, status=400)

    return JsonResponse({
        "error":0,
        "error_note":"Success",
        "merchant_trans_id":merchant_trans_id,
        "merchant_prepare_id":"123456"  # Sizning bazangizdan yoki yaratgan ID
    })
