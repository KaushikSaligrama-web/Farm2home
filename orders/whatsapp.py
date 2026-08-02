def send_order_received_whatsapp(phone, order_id, product_name, delivery_date=None):
    body = f"""✅ *Order Confirmed - Farm2Home*

Order ID: #{order_id}
Product: {product_name}
Expected Delivery: {delivery_date if delivery_date else 'Will be updated soon'}

Thank you for ordering from Farm2Home!
We will update you when your order is out for delivery."""
    
    return send_whatsapp_message(phone, body)