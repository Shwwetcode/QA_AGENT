# Product Specifications - TechGear Checkout

## Discount Codes
The system supports the following promotional codes:
1. **SAVE15**: Applies a 15% discount to the subtotal.
2. **TECH5**: Applies a 5% discount to the subtotal.
* If an invalid code is entered, an error message "Invalid Code" should appear.

## Shipping Rules
* **Standard Shipping**: Free of charge ($0).
* **Express Shipping**: Flat rate of $10, added after the discount calculation.

## Cart Logic
* The "Pay Now" button should only process the order if the cart is not empty.
* The subtotal is the sum of all items in the cart.