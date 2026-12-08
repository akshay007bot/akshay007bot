# Payments: comparison and test plan

## Which gateway (checked 8 Dec 2026)
| | Razorpay | Cashfree |
|---|---|---|
| Setup / monthly fee | ₹0 / ₹0 | ₹0 / ₹0 |
| Standard fee | 2% + 18% GST = **2.36%** | 1.95% + GST (≈2.30%) standard; promotional 0% or 1.6% offers exist, but their end dates conflict between Cashfree's own pages |
| WooCommerce plugin | Official, mature, already installed (off) | Official plugin available |
| Test mode | Yes | Yes |
| UPI / cards / net-banking / wallets | Yes | Yes |

**Decision: Razorpay.** The fee difference is about ₹0.30 on a ₹499 order. Razorpay's plugin is already installed and tested in our stack. Switching later is a 10-minute change if Cashfree confirms a lower rate for your account in writing.

Sources: [Razorpay pricing blog](https://razorpay.com/blog/payment-gateway-pricing-by-business-category-india/), [Cashfree pricing](https://www.cashfree.com/payment-gateway-charges/), [Cashfree pricing docs](https://www.cashfree.com/docs/help/account/pricing), [Cashfree WooCommerce plugin](https://www.cashfree.com/woocommerce-payment-gateway-india/).

## How a payment is trusted before anything ships
1. Razorpay's plugin confirms the payment (signature check on return, plus Razorpay's webhook) and marks the WooCommerce order "Processing" with the Razorpay payment id.
2. The bot refuses any "paid" order without a payment id (🚨 alert, nothing ships).
3. If you add read-only Razorpay API keys to `infra/.env`, the bot also asks Razorpay directly: the payment must be **captured**, in **INR**, for the **exact order amount**. Anything else: 🚨 alert, nothing ships.
4. Only then do risk checks run and the order goes to Qikink.

## Test plan (Razorpay **test mode**, no real money) — we run it together in Step 7
| Test | How | Expected | Result |
|---|---|---|---|
| Success | Test card / UPI `success@razorpay` | Order Processing → sent to Qikink sandbox | ⏳ |
| Failed | UPI `failure@razorpay` | Order stays Pending/Failed, nothing sent | ⏳ |
| Pending/abandoned | Close the payment window | Order Pending; WooCommerce cancels it later; nothing sent | ⏳ |
| Duplicate | Refresh/retry after paying | One Qikink order only (idempotency key `RW<order no>`) | ✅ unit-tested; ⏳ live test |
| Amount mismatch | (simulated) | 🚨 alert, nothing sent | ✅ unit-tested |
| Refund | Refund in WooCommerce | Money back via Razorpay; bot logs it, `/profit` updates | ⏳ |

Live mode is switched on **only after you approve**.
