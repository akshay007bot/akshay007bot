# GST & legal: what I prepared and what a CA must confirm

**I am not a CA or lawyer. Nothing here claims you are compliant.** Please book a one-time CA consultation (often ₹500–₹1,500) before launch and take this page with you.

## Questions for the CA
1. **GST registration.** We sell goods online from our own website to customers in other states. My reading of CGST Act **Section 24** is that inter-state taxable supplies of goods and e-commerce sellers need registration regardless of turnover, with some exemptions for sellers selling *through* marketplaces (not own websites). Do I need GSTIN before the first sale? Can I sell only within my own state until registered?
2. **GST rate and HSN** for printed ceramic mugs, enamel mugs and stainless-steel bottles (my guess: HSN 6912 / 7323; please confirm the rate).
3. **Input tax credit** on Qikink's invoices (printing + shipping) — do I need their GST invoice in my business name?
4. **Business form:** sole proprietorship under my own name is enough? Do I need Udyam (free) or a current account?
5. **Income tax:** how to record revenue, Qikink costs, ads, and refunds for ITR.
6. **TCS/TDS:** any TCS/TDS on payment-gateway settlements for my turnover?

## Already built into the store (based on the Consumer Protection (E-Commerce) Rules, 2020 and the DPDP Act, 2023)
- Seller legal name, address and GSTIN shown on About/Contact (filled from `config/business.env`).
- **Grievance Officer** name and contact, acknowledgement within 48 hours, resolution within 1 month (Contact page).
- Clear Shipping, Returns & refunds (made-to-order rule stated *before* purchase), Terms and Privacy pages.
- Country of origin on every product page (⏳ to be confirmed with Qikink).
- No fake MRP, no fake reviews, only verified buyers can review.
- Privacy: only data needed to deliver the order; shared only with Razorpay, Qikink and the courier; contact for deletion requests.

## What stays switched off until the CA confirms
- The store remains in **"coming soon"** mode, products stay **drafts**, and Razorpay stays **off/test**. Launch only after you approve (Step 9).
- Invoices: once you have a GSTIN, we enable WooCommerce PDF invoices with your GSTIN and HSN codes (free plugin), and set `GST_RATE_PCT` in `.env` so `/profit` separates GST from profit.
