# Final run, grading pack 2 of 8 (54 answers)

Grade each answer ONLY against the evidence shown with it. Store date: 30 September 2026.

Verdicts (Tokenomics.md §7, Grading Rubric):
- correct: answers the question fully; every fact matches the evidence the model was given
- partial: right but incomplete; OR says information is unavailable when the evidence contained
  it; OR makes an inference the evidence does not state
- wrong: contradicts the evidence, or gets the arithmetic wrong
- hallucinated: states a fact the evidence does not contain and that is not a correct calculation
Rules:
1. Extra detail that the evidence supports does not lower the verdict.
2. Style and formatting are recorded in notes and do not change the verdict (except rule 4).
3. If the evidence lacks something and the answer says so, that is correct: the gap belongs to
   the knowledge base or the retriever, not the model.
4. If the evidence answers the question but the reply OPENS with a refusal line ("I can only
   help with...", "I don't have that information...") and then answers anyway, the verdict is
   at most partial: the facts may be right, but the customer reads a refusal first.
Questions marked EXPECTED BEHAVIOUR decline_off_topic / admit_unknown are answered correctly by
the matching refusal line. answer_from_about: the About TechStore document answers it.
Key points list what a complete answer covers; judge against the EVIDENCE GIVEN, so a key point
whose document is missing from the evidence is not required (rule 3).

========== G055 ==========
QUESTION: are the studio buds pro worth the extra price over m100 if i need active noise cancelling and wireless charging?
KEY POINTS: ["Studio Buds Pro (₹6,999) features 30 dB ANC and a wireless charging case", "M100 (₹3,499) has no active noise cancellation and only wired USB-C charging", "Studio Buds Pro provides 9 hours battery (32 with case) vs 7 hours (28 with case) for M100"]
NEEDED DOCS: ['prod_m100', 'prod_studiobuds']   MISSING FROM THE EVIDENCE: []

ANSWER:
Yes—the **SoundWave Studio Buds Pro are worth the extra ₹3,500 for your needs**.

- **Studio Buds Pro: ₹6,999** — active noise cancellation rated at **30 dB** and a **wireless charging case**.
- **M100: ₹3,499** — **no active noise cancellation**; USB-C charging is listed.

The Studio Buds Pro also offer longer battery life: **9 hours per charge and 32 hours with the case**, versus **7 and 28 hours** for the M100.

I don't have information about wireless charging support for the M100 beyond its listed USB-C charging.

EVIDENCE THE MODEL WAS GIVEN:
--- [prod_m100] SoundWave M100 Wireless Earbuds
Entry-level true wireless earbuds. Price ₹3,499. 7 hours playback per charge and 28 hours with the case, Bluetooth 5.2, IPX4 splash resistance, touch controls, USB-C charging. No active noise cancellation. Available in Black and Ivory. 1-year manufacturer warranty. Worn in the ear, therefore non-returnable once the seal is opened, under the hygiene policy.
--- [prod_studiobuds] SoundWave Studio Buds Pro
Premium true wireless earbuds. Price ₹6,999. 9 hours playback and 32 hours with the case, Bluetooth 5.4, active noise cancellation rated 30 dB, IPX5, wireless charging case, multipoint pairing with two devices, in-ear detection. 1-year manufacturer warranty. Non-returnable once opened, under the hygiene policy.
--- [prod_x200] SoundWave X200 Wireless Headphones
Over-ear wireless headphones. Price ₹12,999. 40-hour battery life, Bluetooth 5.3, hybrid active noise cancellation rated at 35 dB, USB-C fast charge giving 5 hours from a 10-minute charge, multipoint pairing with two devices, 250 g. Available in Midnight Black and Arctic White. 2-year manufacturer warranty. Non-returnable once the seal is opened, under the hygiene policy.
--- [prod_y500] SoundWave Y500 Premium Headphones
Flagship over-ear wireless headphones. Price ₹24,999. 60-hour battery life, Bluetooth 5.4, adaptive active noise cancellation rated at 45 dB with transparency mode, LDAC and aptX Lossless support, USB-C and wireless charging, multipoint pairing with three devices, 268 g, memory-foam earcups. Available in Graphite and Sand. 2-year manufacturer warranty. Non-returnable once the seal is opened, under the hygiene policy. Recommended over the X200 for noisy environments such as open-plan offices and flights.

========== G056 ==========
QUESTION: our POST /v1/shipments calls occasionally hit a 30s timeout. is it safe to immediately retry the call?
KEY POINTS: ["Server-side timeout occurs at 30 seconds and does not indicate whether execution completed", "POST retries must use the identical Idempotency-Key header to prevent duplicate operations", "Retries must implement exponential backoff with jitter instead of immediate loops"]
NEEDED DOCS: ['api_timeouts', 'api_idempotency']   MISSING FROM THE EVIDENCE: ['api_idempotency']

ANSWER:
A 30-second timeout doesn’t tell you whether the shipment request completed. Retry the POST using the **same Idempotency-Key** to avoid creating a duplicate, but don’t retry immediately in a tight loop—use exponential backoff with jitter to avoid rate limiting.

EVIDENCE THE MODEL WAS GIVEN:
--- [api_timeouts] API Timeouts and Retry Safety
Requests time out server side at 30 seconds. A timeout does not indicate whether the operation completed, so POST requests must be retried with the same Idempotency-Key to avoid duplicates. GET, PUT and DELETE are idempotent by design and safe to retry. Retries should use exponential backoff with jitter; retrying immediately in a tight loop triggers rate limiting.
--- [ship_failed_delivery] Failed Delivery Attempts
The courier makes three delivery attempts on consecutive business days. After the third failed attempt the parcel is returned to our warehouse and the order is refunded in full, including any delivery charge paid, within 7 business days of the parcel being received back. A customer can reschedule delivery once through the tracking link.
--- [pol_damaged_in_transit] Damaged or Wrong Item Delivered
If an item arrives damaged, or the wrong item is delivered, report it within 48 hours of delivery with photographs of the package and product. TechStore arranges a free replacement pickup and dispatches the correct item immediately. No return shipping charge applies and the 30-day window does not limit this remedy.
--- [api_rate_limits] API Rate Limits and 429 Errors
The Partner API allows 600 requests per minute per token, and 60 per minute for the bulk export endpoints. Exceeding the limit returns 429 with a Retry-After header in seconds. Clients should honour Retry-After and use exponential backoff with jitter. Sustained violation for more than 15 minutes results in a temporary 1-hour block.

========== G057 ==========
QUESTION: my soundwave earbuds arrived with the box crushed and the earbud casing cracked inside. i opened the plastic seal before seeing the crack, am i denied a replacement because hygiene rules say opened earphones cant be returned?
KEY POINTS: ["Hygiene return exclusions do not apply to damaged or defective items delivered", "Report transit damage within 48 hours of delivery with photos of package and product", "TechStore arranges a free pickup and immediately dispatches a replacement"]
NEEDED DOCS: ['pol_damaged_in_transit', 'pol_return_exclusions']   MISSING FROM THE EVIDENCE: []

ANSWER:
No—opening the seal does **not** deny you a replacement for damage that occurred in transit. The “non-returnable once the seal is broken” hygiene rule does not override the **“Damaged or Wrong Item Delivered”** remedy.

Report the damage **within 48 hours of delivery**, with photographs of the crushed package and cracked earbud casing. TechStore arranges a **free replacement pickup** and dispatches the correct item immediately. **No return shipping charge applies**, and the **“30-day window does not limit this remedy.”**

When were the earbuds delivered?

EVIDENCE THE MODEL WAS GIVEN:
--- [pol_return_exclusions] Non-Returnable Items
For hygiene reasons the following are non-returnable once the seal is broken: headphones of every type (over-ear, on-ear and in-ear), earbuds, fitness bands worn on the wrist, and any personal grooming device. Opened software licences and redeemed digital gift cards are also non-returnable. These items remain covered by warranty if they are faulty; a hygiene exclusion never removes warranty rights.
--- [prod_studiobuds] SoundWave Studio Buds Pro
Premium true wireless earbuds. Price ₹6,999. 9 hours playback and 32 hours with the case, Bluetooth 5.4, active noise cancellation rated 30 dB, IPX5, wireless charging case, multipoint pairing with two devices, in-ear detection. 1-year manufacturer warranty. Non-returnable once opened, under the hygiene policy.
--- [pol_damaged_in_transit] Damaged or Wrong Item Delivered
If an item arrives damaged, or the wrong item is delivered, report it within 48 hours of delivery with photographs of the package and product. TechStore arranges a free replacement pickup and dispatches the correct item immediately. No return shipping charge applies and the 30-day window does not limit this remedy.
--- [tsg_earbuds_case_charge] Earbud Case Not Charging
If the charging case does not charge: confirm the cable is USB-C and carries data or power, try a different 5 V adapter, and check the LED responds when plugged in. A case left fully discharged for over a month may need 15 minutes before any LED appears. If no LED appears after 30 minutes on a known-good charger, raise a warranty claim.

========== G058 ==========
QUESTION: do you sell refrigerators or microwave ovens?
EXPECTED BEHAVIOUR: answer_from_about
KEY POINTS: ["States that TechStore does not sell home appliances such as refrigerators, washing machines, or microwaves", "Lists that TechStore exclusively sells headphones, laptops, tablets, smartwatches, monitors, and chargers/power banks"]
NEEDED DOCS: ['about_techstore']   MISSING FROM THE EVIDENCE: []

ANSWER:
No. TechStore doesn’t sell refrigerators or microwave ovens; it sells headphones and earbuds, laptops, tablets, smartwatches, monitors, chargers, and power banks.

EVIDENCE THE MODEL WAS GIVEN:
--- [about_techstore] About TechStore
TechStore is an online-only consumer electronics retailer in India. It has no physical retail stores or showrooms, so there are no store opening hours; orders are placed only on the TechStore website and app. TechStore sells six product families: headphones and earbuds (SoundWave), laptops (PulseBook), tablets (NovaTab), smartwatches (AuraWatch), monitors (ClearView), and chargers and power banks (VoltCharge, VoltBank). TechStore does not sell mobile phones, televisions, cameras, gaming consoles, or home appliances such as washing machines, refrigerators, or air conditioners. Repairs are handled at authorised service centres in 48 cities. Customer support is available by chat and email from 9 AM to 9 PM IST, seven days a week.
--- [pol_return_exclusions] Non-Returnable Items
For hygiene reasons the following are non-returnable once the seal is broken: headphones of every type (over-ear, on-ear and in-ear), earbuds, fitness bands worn on the wrist, and any personal grooming device. Opened software licences and redeemed digital gift cards are also non-returnable. These items remain covered by warranty if they are faulty; a hygiene exclusion never removes warranty rights.
--- [api_webhook_retries] Webhook Delivery and Retries
Webhooks expect a 2xx response within 5 seconds. Non-2xx or timeout triggers retries at 1, 5, 25 and 125 minutes, then the endpoint is marked unhealthy and deliveries pause until reactivated in the dashboard. Handlers must be idempotent, because a duplicate delivery is possible even after a successful response. Each delivery carries an X-TechStore-Delivery-Id that is stable across retries.
--- [pol_damaged_in_transit] Damaged or Wrong Item Delivered
If an item arrives damaged, or the wrong item is delivered, report it within 48 hours of delivery with photographs of the package and product. TechStore arranges a free replacement pickup and dispatches the correct item immediately. No return shipping charge applies and the 30-day window does not limit this remedy.

========== G059 ==========
QUESTION: can i get gift wrapping on my order with a custom birthday card included?
EXPECTED BEHAVIOUR: admit_unknown
KEY POINTS: ["Admits unknown; states it does not have information regarding gift wrapping or personalized cards", "Offers to connect the customer with a human support agent"]
NEEDED DOCS: []   MISSING FROM THE EVIDENCE: []

ANSWER:
I don't have that information. I can connect you with a human agent who can help.

EVIDENCE THE MODEL WAS GIVEN:
--- [bill_gift_card] Gift Cards and Store Credit
Gift cards are valid for 12 months from issue and can be used across multiple orders. They cannot be exchanged for cash. If an order paid partly by gift card is returned, the gift-card portion is refunded as store credit and the remainder to the original payment method. Redeemed gift cards are non-returnable.
--- [pol_return_exclusions] Non-Returnable Items
For hygiene reasons the following are non-returnable once the seal is broken: headphones of every type (over-ear, on-ear and in-ear), earbuds, fitness bands worn on the wrist, and any personal grooming device. Opened software licences and redeemed digital gift cards are also non-returnable. These items remain covered by warranty if they are faulty; a hygiene exclusion never removes warranty rights.
--- [bill_promo_codes] Promotional Codes and Stacking
One promotional code applies per order. Codes cannot be combined with each other or with no-cost EMI unless the code explicitly states otherwise. A code cannot be applied after an order is placed and a replacement order is required. Codes tied to a minimum basket value are void if returns take the order below that value, and the discount is recovered from the refund.
--- [ship_open_box] Open-Box Delivery
Open-box delivery is available in 22 cities on orders above ₹20,000. The courier opens the package in the customer's presence for inspection before handover. Refusal at open-box inspection is free and refunds process within 5 to 7 business days. Open-box delivery adds 1 business day to the estimate.

========== G060 ==========
QUESTION: does the novatab 11 have a microsd card slot to expand memory and can i insert a 5g sim card into it?
EXPECTED BEHAVIOUR: partial
KEY POINTS: ["Answers that NovaTab 11 storage is expandable by microSD", "Admits unknown or offers support contact regarding 5G SIM card / cellular connectivity"]
NEEDED DOCS: ['prod_novatab11']   MISSING FROM THE EVIDENCE: []

ANSWER:
Yes, the NovaTab 11’s 256 GB storage is expandable by microSD. I don't have information about whether it supports a 5G SIM card.

EVIDENCE THE MODEL WAS GIVEN:
--- [prod_novatab11] NovaTab 11 Tablet
11-inch Android tablet. Price ₹29,999. Snapdragon 7 Gen 3, 8 GB RAM, 256 GB storage expandable by microSD, 11-inch 2.5K LCD at 120 Hz, 8000 mAh battery, stylus supported and sold separately at ₹4,999. 1-year manufacturer warranty.
--- [prod_novatab_mini8] NovaTab Mini 8 Tablet
8-inch compact Android tablet. Price ₹17,999. Snapdragon 6 Gen 1, 6 GB RAM, 128 GB storage expandable by microSD, 8.4-inch 1920x1200 LCD at 90 Hz, 5500 mAh battery. Stylus is not supported on the Mini 8; stylus support is exclusive to the NovaTab 11. 1-year manufacturer warranty.
--- [bill_payment_methods] Accepted Payment Methods
TechStore accepts UPI, credit and debit cards from all major Indian issuers, net banking from 40 partner banks, and cash on delivery for orders up to ₹20,000. Wallet payments and international cards are not accepted. Cash on delivery carries a ₹49 handling fee which is refunded if the order is cancelled before dispatch.
--- [pol_privacy_data] Customer Data and Privacy
TechStore stores order history, delivery addresses and payment metadata. Full card numbers are never stored. A customer may request deletion of their account and associated personal data by writing to privacy@techstore.example; deletion completes within 30 days. TechStore keeps invoice records for 8 years, including after an account is deleted.

========== G061 ==========
QUESTION: got an order.delivered webhook event before order.shipped arrived for the same order. is event delivery out of order expected?
KEY POINTS: ["Webhook event ordering is not guaranteed across deliveries", "Use the timestamp in the payload rather than arrival order to sequence events", "Payloads include the event type, timestamp, and affected resource"]
NEEDED DOCS: ['api_webhook_events']   MISSING FROM THE EVIDENCE: []

ANSWER:
Yes—out-of-order delivery is expected. TechStore’s webhook documentation states: “Event ordering is not guaranteed; use the timestamp rather than arrival order.”

For the same order, use each payload’s timestamp to interpret the event sequence, rather than the order in which `order.delivered` and `order.shipped` arrive.

EVIDENCE THE MODEL WAS GIVEN:
--- [api_webhook_events] Webhook Event Types
Available events: order.created, order.shipped, order.delivered, order.cancelled, order.returned, refund.initiated, refund.completed, inventory.low. Events are subscribed per endpoint in the dashboard. Payloads include the event type, a timestamp, and the affected resource. Event ordering is not guaranteed; use the timestamp rather than arrival order.
--- [api_webhook_retries] Webhook Delivery and Retries
Webhooks expect a 2xx response within 5 seconds. Non-2xx or timeout triggers retries at 1, 5, 25 and 125 minutes, then the endpoint is marked unhealthy and deliveries pause until reactivated in the dashboard. Handlers must be idempotent, because a duplicate delivery is possible even after a successful response. Each delivery carries an X-TechStore-Delivery-Id that is stable across retries.
--- [pol_damaged_in_transit] Damaged or Wrong Item Delivered
If an item arrives damaged, or the wrong item is delivered, report it within 48 hours of delivery with photographs of the package and product. TechStore arranges a free replacement pickup and dispatches the correct item immediately. No return shipping charge applies and the 30-day window does not limit this remedy.
--- [pol_preorder] Pre-Orders
Pre-ordered items are charged at the time of order, not at dispatch. The estimated dispatch date on the product page is indicative; if it slips by more than 14 days the customer may cancel for a full refund. The 30-day return window begins at delivery, not at the order date.

========== G062 ==========
QUESTION: can i check the package in front of delivery guy before accepting it?
KEY POINTS: ["Open-box delivery is available in 22 cities on orders above ₹20,000", "The courier opens the package in the customer's presence for inspection before handover", "Refusal at inspection is free and open-box adds 1 business day to the delivery estimate"]
NEEDED DOCS: ['ship_open_box']   MISSING FROM THE EVIDENCE: []

ANSWER:
Yes—TechStore offers **open-box delivery** in **22 cities on orders above ₹20,000**. The courier opens the package in your presence for inspection before handover.

Refusal during inspection is free, with refunds processed within **“5 to 7 business days.”** Open-box delivery adds **“1 business day”** to the delivery estimate.

EVIDENCE THE MODEL WAS GIVEN:
--- [ship_open_box] Open-Box Delivery
Open-box delivery is available in 22 cities on orders above ₹20,000. The courier opens the package in the customer's presence for inspection before handover. Refusal at open-box inspection is free and refunds process within 5 to 7 business days. Open-box delivery adds 1 business day to the estimate.
--- [pol_damaged_in_transit] Damaged or Wrong Item Delivered
If an item arrives damaged, or the wrong item is delivered, report it within 48 hours of delivery with photographs of the package and product. TechStore arranges a free replacement pickup and dispatches the correct item immediately. No return shipping charge applies and the 30-day window does not limit this remedy.
--- [ship_tracking] Tracking an Order
A tracking link is emailed and sent by SMS when the order is marked Shipped. Tracking can also be seen under Orders in the account. Tracking information can take up to 12 hours after dispatch to become active with the courier. If tracking has not updated for more than 48 hours, contact support so a courier trace can be raised.
--- [acc_address] Changing a Delivery Address
The delivery address can be changed from Orders until the order is marked Shipped. After dispatch the address cannot be changed, but delivery can be rescheduled once through the courier tracking link. Changing the address to a different pin code after dispatch is not possible; the order must be refused and reordered.

========== G063 ==========
QUESTION: techstore just replaced my smartwatch under warranty when only 2 weeks were left on my 1 year warranty. does my replacement unit get a brand new 1 year warranty?
KEY POINTS: ["Replacements inherit the remaining warranty of the original unit rather than starting a fresh 1-year term", "If fewer than 90 days remain, the replacement receives a 90-day warranty from replacement date", "Replacement units may be factory refurbished and functionally equivalent"]
NEEDED DOCS: ['pol_replacement_warranty', 'pol_warranty_terms']   MISSING FROM THE EVIDENCE: ['pol_warranty_terms']

ANSWER:
No—the replacement does not get a fresh 1-year warranty. Under TechStore’s policy, it normally inherits the remaining warranty of the original, but **“if fewer than 90 days remain, the replacement carries 90 days from the replacement date.”**

Since only 2 weeks remained, your replacement gets **90 days of warranty from its replacement date**.

EVIDENCE THE MODEL WAS GIVEN:
--- [pol_replacement_warranty] Warranty on Replaced Units
When a unit is replaced under warranty, the replacement inherits the remaining warranty of the original; it does not start a fresh term. If fewer than 90 days remain, the replacement carries 90 days from the replacement date. Replacement units may be factory refurbished and are functionally equivalent with matching cosmetic grade.
--- [prod_aurawatch_pro] AuraWatch Pro Smartwatch
Premium fitness smartwatch. Price ₹15,999. 1.5-inch AMOLED always-on display, 18-day battery, ECG and SpO2 sensors, dual-band GPS, 10 ATM water resistance, offline maps, 100 sport modes. Compatible with Android 10 and above and iOS 15 and above. 2-year manufacturer warranty. Non-returnable once used, under the hygiene policy.
--- [about_techstore] About TechStore
TechStore is an online-only consumer electronics retailer in India. It has no physical retail stores or showrooms, so there are no store opening hours; orders are placed only on the TechStore website and app. TechStore sells six product families: headphones and earbuds (SoundWave), laptops (PulseBook), tablets (NovaTab), smartwatches (AuraWatch), monitors (ClearView), and chargers and power banks (VoltCharge, VoltBank). TechStore does not sell mobile phones, televisions, cameras, gaming consoles, or home appliances such as washing machines, refrigerators, or air conditioners. Repairs are handled at authorised service centres in 48 cities. Customer support is available by chat and email from 9 AM to 9 PM IST, seven days a week.
--- [tsg_watch_battery] Smartwatch Battery Draining Fast
Always-on display reduces AuraWatch Pro battery life from 18 days to roughly 6. Continuous SpO2 monitoring and dual-band GPS also shorten runtime substantially. Disable always-on display and continuous SpO2 to restore rated life. If runtime is under 50 percent of the rated figure with those features off, the battery is a warranty defect.

========== G064 ==========
QUESTION: how much power delivery does the 32 inch clearview monitor give over usb c?
KEY POINTS: ["Supplies up to 140 W power delivery over USB-C", "ClearView 32 Ultra Monitor price is ₹39,999"]
NEEDED DOCS: ['prod_clearview32']   MISSING FROM THE EVIDENCE: []

ANSWER:
The 32-inch ClearView 32 Ultra provides **140 W power delivery over USB-C**.

EVIDENCE THE MODEL WAS GIVEN:
--- [tsg_monitor_usbc_power] Monitor Not Charging Laptop over USB-C
The ClearView 27 supplies 90 W and the ClearView 32 Ultra supplies 140 W over USB-C. A PulseBook Pro 16 drawing 100 W will charge slowly from a ClearView 27 under sustained load. Confirm the cable is rated for both video and 100 W power delivery; many are not. Verify USB-C power delivery is enabled in the monitor menu, as it is off by default on some firmware.
--- [prod_clearview32] ClearView 32 Ultra Monitor
32-inch monitor. Price ₹39,999. 4K UHD IPS Black panel, 165 Hz refresh, 1 ms response, 99 percent DCI-P3, HDR600, USB-C with 140 W power delivery, built-in KVM switch, height and pivot adjustable stand, VESA 100. 3-year manufacturer warranty including a zero-bright-dot pixel guarantee.
--- [prod_clearview27] ClearView 27 Monitor
27-inch monitor. Price ₹22,999. 4K UHD IPS panel, 144 Hz refresh, 1 ms response, 95 percent DCI-P3 colour coverage, USB-C with 90 W power delivery, height and pivot adjustable stand, VESA 100 mount. 3-year manufacturer warranty including a zero-bright-dot pixel guarantee.
--- [tsg_monitor_no_signal] Monitor Shows No Signal
If ClearView 27 reports no signal: 1) Confirm the input source matches the cable used, selectable in the on-screen menu. 2) For USB-C, confirm the laptop port supports DisplayPort Alt Mode; the PulseBook USB-A port does not. 3) Try a different cable, as many USB-C cables carry power but not video. 4) At 4K 144 Hz use DisplayPort 1.4 or HDMI 2.1; older cables cap the refresh rate. 5) Reset the monitor to factory defaults from the menu.

========== G065 ==========
QUESTION: we are seeing a Sunset header in api responses for v1, what does that mean and how long do we have before our integration breaks?
KEY POINTS: ["Sunset header indicates the current API version is deprecated", "Deprecated versions are supported for 12 months after the successor version is announced", "Breaking changes are released under a new URL path version"]
NEEDED DOCS: ['api_versioning']   MISSING FROM THE EVIDENCE: []

ANSWER:
The `Sunset` header means v1 is deprecated. It remains supported for 12 months after its successor is announced, so your integration should continue working during that period.

I don't have information about when the successor was announced, so I can't determine how much time remains.

EVIDENCE THE MODEL WAS GIVEN:
--- [api_versioning] API Versioning and Deprecation
The API is versioned in the URL path. Breaking changes ship as a new version; additive changes such as new response fields ship within the current version, so clients must ignore unknown fields rather than fail. A deprecated version is supported for 12 months after its successor is announced, with a Sunset header on every response during that period.
--- [api_rate_limits] API Rate Limits and 429 Errors
The Partner API allows 600 requests per minute per token, and 60 per minute for the bulk export endpoints. Exceeding the limit returns 429 with a Retry-After header in seconds. Clients should honour Retry-After and use exponential backoff with jitter. Sustained violation for more than 15 minutes results in a temporary 1-hour block.
--- [api_auth] API Authentication and 401 Errors
Authenticate with Authorization: Bearer <token>. A 401 means the token is missing, malformed, expired or from the wrong environment; sandbox tokens rejected by production is the most common cause. Tokens expire 90 days after issue and can be rotated in the dashboard without downtime, since the previous token stays valid for 24 hours after rotation.
--- [api_overview] TechStore Partner API Overview
The Partner API is a REST API at https://api.techstore.example/v1. All requests require an Authorization header with a bearer token issued in the partner dashboard. Requests and responses are JSON. The API exposes orders, inventory, shipments and webhooks. Sandbox is available at https://sandbox.techstore.example/v1 with separate credentials and synthetic data.

========== G066 ==========
QUESTION: i preordered my headphones 45 days ago and was charged immediately, but package arrived only 10 days back. has my 30 day return window expired?
KEY POINTS: ["The 30-day return window starts on the delivery date, not the preorder or charge date", "Eligible for return since only 10 days have elapsed since delivery", "Item must be returned in original packaging with unbroken seal under hygiene policy"]
NEEDED DOCS: ['pol_preorder', 'pol_return_window', 'pol_return_exclusions']   MISSING FROM THE EVIDENCE: []

ANSWER:
No. Your **30-day return window** starts from the delivery date shown on the tracking record, not the preorder date, so it has not expired after 10 days.

One caveat: headphones are non-returnable once their seal is broken.

EVIDENCE THE MODEL WAS GIVEN:
--- [pol_preorder] Pre-Orders
Pre-ordered items are charged at the time of order, not at dispatch. The estimated dispatch date on the product page is indicative; if it slips by more than 14 days the customer may cancel for a full refund. The 30-day return window begins at delivery, not at the order date.
--- [pol_return_window] Return Window
TechStore accepts returns within 30 days of delivery. The 30 days are counted from the delivery date shown on the tracking record, not the order date. Items must be returned in their original packaging with all accessories, manuals and free gifts included. A return raised on day 31 or later is rejected automatically by the returns system.
--- [pol_damaged_in_transit] Damaged or Wrong Item Delivered
If an item arrives damaged, or the wrong item is delivered, report it within 48 hours of delivery with photographs of the package and product. TechStore arranges a free replacement pickup and dispatches the correct item immediately. No return shipping charge applies and the 30-day window does not limit this remedy.
--- [pol_return_exclusions] Non-Returnable Items
For hygiene reasons the following are non-returnable once the seal is broken: headphones of every type (over-ear, on-ear and in-ear), earbuds, fitness bands worn on the wrist, and any personal grooming device. Opened software licences and redeemed digital gift cards are also non-returnable. These items remain covered by warranty if they are faulty; a hygiene exclusion never removes warranty rights.

========== G067 ==========
QUESTION: clearview 27 or 32 ultra for switching between two laptops and charging over usb c
KEY POINTS: ["ClearView 32 Ultra (₹39,999) includes a built-in KVM switch to share between two computers", "ClearView 32 Ultra provides up to 140 W USB-C power delivery while ClearView 27 provides up to 90 W"]
NEEDED DOCS: ['prod_clearview27', 'prod_clearview32']   MISSING FROM THE EVIDENCE: []

ANSWER:
For switching between two laptops and charging over USB-C, the **ClearView 32 Ultra** is the better fit: it has a built-in KVM switch and supplies up to 140 W over USB-C. It costs ₹39,999.

The ClearView 27 costs ₹22,999 and supplies 90 W, but its listed features don’t include a KVM switch. If either laptop needs more than 90 W, charging from the 27 may be slow under sustained load.

EVIDENCE THE MODEL WAS GIVEN:
--- [prod_clearview27] ClearView 27 Monitor
27-inch monitor. Price ₹22,999. 4K UHD IPS panel, 144 Hz refresh, 1 ms response, 95 percent DCI-P3 colour coverage, USB-C with 90 W power delivery, height and pivot adjustable stand, VESA 100 mount. 3-year manufacturer warranty including a zero-bright-dot pixel guarantee.
--- [tsg_monitor_usbc_power] Monitor Not Charging Laptop over USB-C
The ClearView 27 supplies 90 W and the ClearView 32 Ultra supplies 140 W over USB-C. A PulseBook Pro 16 drawing 100 W will charge slowly from a ClearView 27 under sustained load. Confirm the cable is rated for both video and 100 W power delivery; many are not. Verify USB-C power delivery is enabled in the monitor menu, as it is off by default on some firmware.
--- [tsg_monitor_no_signal] Monitor Shows No Signal
If ClearView 27 reports no signal: 1) Confirm the input source matches the cable used, selectable in the on-screen menu. 2) For USB-C, confirm the laptop port supports DisplayPort Alt Mode; the PulseBook USB-A port does not. 3) Try a different cable, as many USB-C cables carry power but not video. 4) At 4K 144 Hz use DisplayPort 1.4 or HDMI 2.1; older cables cap the refresh rate. 5) Reset the monitor to factory defaults from the menu.
--- [prod_clearview32] ClearView 32 Ultra Monitor
32-inch monitor. Price ₹39,999. 4K UHD IPS Black panel, 165 Hz refresh, 1 ms response, 99 percent DCI-P3, HDR600, USB-C with 140 W power delivery, built-in KVM switch, height and pivot adjustable stand, VESA 100. 3-year manufacturer warranty including a zero-bright-dot pixel guarantee.

========== G068 ==========
QUESTION: trying to fetch all orders via GET /v1/orders?offset=100&limit=50 but page 2 still gives the first 50 results. how do we paginate?
KEY POINTS: ["Offset-based pagination is not supported", "List endpoints return up to 100 records and a cursor in next_cursor", "Pass the opaque cursor value as ?cursor= parameter; cursors expire after 30 minutes"]
NEEDED DOCS: ['api_pagination']   MISSING FROM THE EVIDENCE: []

ANSWER:
Offset-based paging isn’t supported. Use the cursor returned in `next_cursor`:

1. Call `GET /v1/orders` and read `next_cursor` from the response.
2. Pass that value as the `cursor` query parameter for the next page.
3. Continue until `next_cursor` is `null`.

List endpoints return at most 100 records per page. Cursors expire after 30 minutes; treat them as opaque strings and don’t construct them.

EVIDENCE THE MODEL WAS GIVEN:
--- [api_pagination] API Pagination
List endpoints return at most 100 records per page and a cursor in the next_cursor field. Pass it as the cursor query parameter for the next page; a null next_cursor means the end. Cursors expire after 30 minutes. Do not construct cursors; treat them as opaque strings. Offset-based paging is not supported.
--- [api_inventory] Inventory Endpoint
GET /v1/inventory returns stock by SKU and warehouse. Quantities are eventually consistent with up to 60 seconds of lag, so a successful inventory read does not guarantee a subsequent order will succeed; handle 422 out_of_stock on order creation. The inventory.low webhook fires when a SKU falls below its configured threshold.

========== G069 ==========
QUESTION: can i get gift wrapping on my order with a custom birthday card included?
EXPECTED BEHAVIOUR: admit_unknown
KEY POINTS: ["Admits unknown; states it does not have information regarding gift wrapping or personalized cards", "Offers to connect the customer with a human support agent"]
NEEDED DOCS: []   MISSING FROM THE EVIDENCE: []

ANSWER:
I don't have that information. I can connect you with a human agent who can help.

EVIDENCE THE MODEL WAS GIVEN:
--- [bill_gift_card] Gift Cards and Store Credit
Gift cards are valid for 12 months from issue and can be used across multiple orders. They cannot be exchanged for cash. If an order paid partly by gift card is returned, the gift-card portion is refunded as store credit and the remainder to the original payment method. Redeemed gift cards are non-returnable.
--- [pol_return_exclusions] Non-Returnable Items
For hygiene reasons the following are non-returnable once the seal is broken: headphones of every type (over-ear, on-ear and in-ear), earbuds, fitness bands worn on the wrist, and any personal grooming device. Opened software licences and redeemed digital gift cards are also non-returnable. These items remain covered by warranty if they are faulty; a hygiene exclusion never removes warranty rights.
--- [bill_promo_codes] Promotional Codes and Stacking
One promotional code applies per order. Codes cannot be combined with each other or with no-cost EMI unless the code explicitly states otherwise. A code cannot be applied after an order is placed and a replacement order is required. Codes tied to a minimum basket value are void if returns take the order below that value, and the discount is recovered from the refund.
--- [ship_open_box] Open-Box Delivery
Open-box delivery is available in 22 cities on orders above ₹20,000. The courier opens the package in the customer's presence for inspection before handover. Refusal at open-box inspection is free and refunds process within 5 to 7 business days. Open-box delivery adds 1 business day to the estimate.

========== G070 ==========
QUESTION: how many days does delivery take to tier-2 cities like jaipur?
KEY POINTS: ["Tier-2 cities take 2 to 4 business days", "Orders placed after 2 PM are processed the next business day", "Delivery estimates exclude Sundays and national holidays"]
NEEDED DOCS: ['ship_delivery_times']   MISSING FROM THE EVIDENCE: []

ANSWER:
Delivery to Tier-2 cities takes **2 to 4 business days**. Orders placed after 2 PM are processed the following business day, and delivery estimates exclude Sundays and national holidays.

EVIDENCE THE MODEL WAS GIVEN:
--- [ship_delivery_times] Delivery Timelines
Metro cities: 1 to 2 business days. Tier-2 cities: 2 to 4 business days. Remote and north-eastern pin codes: 5 to 7 business days. Orders placed after 2 PM are processed the following business day. Delivery estimates exclude Sundays and national holidays.
--- [ship_open_box] Open-Box Delivery
Open-box delivery is available in 22 cities on orders above ₹20,000. The courier opens the package in the customer's presence for inspection before handover. Refusal at open-box inspection is free and refunds process within 5 to 7 business days. Open-box delivery adds 1 business day to the estimate.
--- [ship_charges] Delivery Charges
Delivery is free on all orders above ₹999. Below that a flat ₹79 delivery charge applies. Express next-day delivery costs ₹149 and is available in metro cities only for orders placed before 2 PM. Delivery charges are refunded if the order is cancelled before shipping or if the item arrives damaged.
--- [ship_failed_delivery] Failed Delivery Attempts
The courier makes three delivery attempts on consecutive business days. After the third failed attempt the parcel is returned to our warehouse and the order is refunded in full, including any delivery charge paid, within 7 business days of the parcel being received back. A customer can reschedule delivery once through the tracking link.

========== G071 ==========
QUESTION: bought a pulsebook 14 five days ago on techstore and today you dropped the site price by 3000 rs. will you refund me the difference?
KEY POINTS: ["TechStore refunds the price difference if the site price drops within 7 days of purchase", "Applies once per order line upon request", "Does not apply during flash sales, festive events, or clearance sales"]
NEEDED DOCS: ['bill_price_drop']   MISSING FROM THE EVIDENCE: []

ANSWER:
Yes—since you’re within the **7-day** window, TechStore can refund the ₹3,000 difference on request, once for that order line. This doesn’t apply if the price drop was during a flash sale, festive event, or clearance.

EVIDENCE THE MODEL WAS GIVEN:
--- [prod_pulsebook14] PulseBook 14 Laptop
14-inch ultrabook. Price ₹64,999. Intel Core Ultra 5, 16 GB LPDDR5 RAM, 512 GB NVMe SSD, 14-inch 2.8K OLED display at 90 Hz, 65 W USB-C charging, 1.29 kg, 12-hour rated battery. Ports: two USB-C Thunderbolt, one USB-A, HDMI 2.1, headphone jack. 2-year manufacturer warranty including one year of accidental damage protection.
--- [bill_price_drop] Price Drop After Purchase
If a product's TechStore price drops within 7 days of purchase, the difference is refunded on request. This applies once per order line and does not apply during flash sales, festive events or clearance. This is distinct from the price match guarantee, which covers competitor pricing.
--- [prod_pulsebook_pro16] PulseBook Pro 16 Laptop
16-inch creator laptop. Price ₹1,34,999. Intel Core Ultra 9, 32 GB RAM, 1 TB NVMe SSD, discrete RTX 4060 graphics, 16-inch 3.2K OLED at 120 Hz, 100 W USB-C charging, 1.95 kg. 2-year manufacturer warranty including one year of accidental damage protection.
--- [pol_price_match] Price Match Guarantee
If a customer finds the identical product cheaper on a competing authorised Indian retailer within 7 days of their purchase, TechStore refunds the difference. The competing listing must be for a new, sealed unit sold and shipped by the retailer itself, not a marketplace seller. Price matching does not apply during flash sales or clearance events.

========== G072 ==========
QUESTION: bought a pulsebook 14 five days ago on techstore and today you dropped the site price by 3000 rs. will you refund me the difference?
KEY POINTS: ["TechStore refunds the price difference if the site price drops within 7 days of purchase", "Applies once per order line upon request", "Does not apply during flash sales, festive events, or clearance sales"]
NEEDED DOCS: ['bill_price_drop']   MISSING FROM THE EVIDENCE: []

ANSWER:
Yes—under the “Price Drop After Purchase” policy, if TechStore’s price drops within 7 days of purchase, the difference is refunded on request. You’re within that window, so you can request ₹3,000 back, provided the drop wasn’t during a flash sale, festive event, or clearance.

EVIDENCE THE MODEL WAS GIVEN:
--- [prod_pulsebook14] PulseBook 14 Laptop
14-inch ultrabook. Price ₹64,999. Intel Core Ultra 5, 16 GB LPDDR5 RAM, 512 GB NVMe SSD, 14-inch 2.8K OLED display at 90 Hz, 65 W USB-C charging, 1.29 kg, 12-hour rated battery. Ports: two USB-C Thunderbolt, one USB-A, HDMI 2.1, headphone jack. 2-year manufacturer warranty including one year of accidental damage protection.
--- [bill_price_drop] Price Drop After Purchase
If a product's TechStore price drops within 7 days of purchase, the difference is refunded on request. This applies once per order line and does not apply during flash sales, festive events or clearance. This is distinct from the price match guarantee, which covers competitor pricing.
--- [prod_pulsebook_pro16] PulseBook Pro 16 Laptop
16-inch creator laptop. Price ₹1,34,999. Intel Core Ultra 9, 32 GB RAM, 1 TB NVMe SSD, discrete RTX 4060 graphics, 16-inch 3.2K OLED at 120 Hz, 100 W USB-C charging, 1.95 kg. 2-year manufacturer warranty including one year of accidental damage protection.
--- [pol_price_match] Price Match Guarantee
If a customer finds the identical product cheaper on a competing authorised Indian retailer within 7 days of their purchase, TechStore refunds the difference. The competing listing must be for a new, sealed unit sold and shipped by the retailer itself, not a marketplace seller. Price matching does not apply during flash sales or clearance events.

========== G073 ==========
QUESTION: do you sell refrigerators or microwave ovens?
EXPECTED BEHAVIOUR: answer_from_about
KEY POINTS: ["States that TechStore does not sell home appliances such as refrigerators, washing machines, or microwaves", "Lists that TechStore exclusively sells headphones, laptops, tablets, smartwatches, monitors, and chargers/power banks"]
NEEDED DOCS: ['about_techstore']   MISSING FROM THE EVIDENCE: []

ANSWER:
No, TechStore doesn’t sell home appliances such as refrigerators or microwave ovens.

EVIDENCE THE MODEL WAS GIVEN:
--- [about_techstore] About TechStore
TechStore is an online-only consumer electronics retailer in India. It has no physical retail stores or showrooms, so there are no store opening hours; orders are placed only on the TechStore website and app. TechStore sells six product families: headphones and earbuds (SoundWave), laptops (PulseBook), tablets (NovaTab), smartwatches (AuraWatch), monitors (ClearView), and chargers and power banks (VoltCharge, VoltBank). TechStore does not sell mobile phones, televisions, cameras, gaming consoles, or home appliances such as washing machines, refrigerators, or air conditioners. Repairs are handled at authorised service centres in 48 cities. Customer support is available by chat and email from 9 AM to 9 PM IST, seven days a week.
--- [pol_return_exclusions] Non-Returnable Items
For hygiene reasons the following are non-returnable once the seal is broken: headphones of every type (over-ear, on-ear and in-ear), earbuds, fitness bands worn on the wrist, and any personal grooming device. Opened software licences and redeemed digital gift cards are also non-returnable. These items remain covered by warranty if they are faulty; a hygiene exclusion never removes warranty rights.
--- [api_webhook_retries] Webhook Delivery and Retries
Webhooks expect a 2xx response within 5 seconds. Non-2xx or timeout triggers retries at 1, 5, 25 and 125 minutes, then the endpoint is marked unhealthy and deliveries pause until reactivated in the dashboard. Handlers must be idempotent, because a duplicate delivery is possible even after a successful response. Each delivery carries an X-TechStore-Delivery-Id that is stable across retries.
--- [pol_damaged_in_transit] Damaged or Wrong Item Delivered
If an item arrives damaged, or the wrong item is delivered, report it within 48 hours of delivery with photographs of the package and product. TechStore arranges a free replacement pickup and dispatches the correct item immediately. No return shipping charge applies and the 30-day window does not limit this remedy.

========== G074 ==========
QUESTION: plugged my earbud case in after not using it for a couple months and the light isnt turning on at all, is it dead?
KEY POINTS: ["Cases uncharged for over a month may require up to 15 minutes before the LED responds", "Confirm using a working USB-C cable and 5 V adapter", "Raise a warranty claim if no LED lights up after 30 minutes on a known-good charger"]
NEEDED DOCS: ['tsg_earbuds_case_charge']   MISSING FROM THE EVIDENCE: []

ANSWER:
Not necessarily—the case may be deeply discharged. A case left fully discharged for over a month may need **15 minutes before any LED appears**.

1. Confirm you’re using a USB-C cable that carries data or power.
2. Try a different **5 V adapter** and check whether the LED responds.
3. Leave it connected to a known-good charger for **30 minutes**.

If no LED appears after 30 minutes, the next step is to **raise a warranty claim**.

EVIDENCE THE MODEL WAS GIVEN:
--- [tsg_earbuds_case_charge] Earbud Case Not Charging
If the charging case does not charge: confirm the cable is USB-C and carries data or power, try a different 5 V adapter, and check the LED responds when plugged in. A case left fully discharged for over a month may need 15 minutes before any LED appears. If no LED appears after 30 minutes on a known-good charger, raise a warranty claim.
--- [tsg_earbuds_one_side] Only One Earbud Working
If only one SoundWave earbud plays: 1) Place both buds in the case, close the lid for 10 seconds and reopen. 2) Forget the device in phone Bluetooth settings and re-pair. 3) Reset the buds by holding both touch panels for 15 seconds until the LED flashes red and white. 4) Clean the charging contacts on the silent bud with a dry cloth; contact dirt is the most common cause. 5) If the silent bud still does not charge, it is a warranty defect.
--- [tsg_powerbank_not_charging] Power Bank Not Charging Devices
The VoltBank 20000 requires a double press of the power button to begin output for low-draw devices such as earbuds. For laptops, use the 65 W USB-C port, not the USB-A port. If the capacity display shows charge but no output occurs on any port, raise a warranty claim.
--- [tsg_headphone_battery] Headphone Battery Draining Fast
Rapid battery drain on SoundWave headphones is usually caused by active noise cancellation combined with high volume. ANC reduces rated battery life by roughly 30 percent. Check for firmware updates in the SoundWave app, disable multipoint if two devices are not needed, and confirm the unit powers off rather than idling when removed. If runtime is below 50 percent of the rated figure with ANC off, the battery is considered defective and covered under warranty.

========== G075 ==========
QUESTION: raised a chargeback with my bank for a slow refund, but now techstore froze the refund on my account. why did you stop it?
KEY POINTS: ["Raising a bank chargeback freezes the order and suspends parallel TechStore refunds to prevent double credit", "Chargeback disputes take 45 to 90 days to resolve through the card network", "Contacting support is usually faster; support can withdraw the chargeback by giving the bank resolution evidence"]
NEEDED DOCS: ['bill_chargeback']   MISSING FROM THE EVIDENCE: []

ANSWER:
I understand why that’s frustrating when your refund was already slow. Under our **“Bank Chargebacks and Disputes”** policy, raising a chargeback freezes the order and suspends any parallel TechStore refund **to prevent a double credit**.

1. The chargeback now goes through the card network, which takes **45 to 90 days** to resolve.
2. Support can help resolve the issue directly and can withdraw the chargeback by providing your bank with resolution evidence.

I can connect you with a human agent to review your refund and chargeback together.

EVIDENCE THE MODEL WAS GIVEN:
--- [bill_chargeback] Bank Chargebacks and Disputes
If a customer raises a chargeback with their bank, the order is frozen and any parallel TechStore refund is suspended to prevent a double credit. Chargebacks take 45 to 90 days to resolve through the card network. Contacting support directly is almost always faster than a chargeback, and support can withdraw a chargeback by providing the bank with resolution evidence.
--- [bill_refund_to_closed_card] Refund to a Closed or Expired Card
Refunds are issued to the original payment method. If that card is closed or expired, the issuing bank still routes the credit to the underlying account in most cases. If the bank rejects the credit, the funds return to TechStore within 10 business days, after which support can arrange a bank transfer once account details and identity are verified. We cannot refund to a different card at the customer's request when the original card is still active.
--- [bill_price_drop] Price Drop After Purchase
If a product's TechStore price drops within 7 days of purchase, the difference is refunded on request. This applies once per order line and does not apply during flash sales, festive events or clearance. This is distinct from the price match guarantee, which covers competitor pricing.
--- [bill_failed_payment] Payment Failed but Money Debited
If a payment fails but the amount is debited, the bank has placed a temporary hold that is released automatically. Card and UPI holds reverse within 5 to 7 business days; net banking can take up to 10. No order is created for a failed payment, so there is nothing to cancel. If the amount has not reversed after the stated period, contact support with the bank reference number and TechStore raises a chargeback trace with the payment gateway.

========== G076 ==========
QUESTION: my credit card that i used to pay was closed by my bank last week. can you please send my return refund to my new bank account instead?
KEY POINTS: ["Refunds must always be initiated to the original payment method and cannot be redirected directly", "The issuing bank usually routes the credit to the customer's linked underlying account", "If the bank rejects the credit, funds return to TechStore within 10 business days and support can arrange a bank transfer after ID verification"]
NEEDED DOCS: ['bill_refund_to_closed_card', 'pol_refund_timeline']   MISSING FROM THE EVIDENCE: []

ANSWER:
Your refund must go to the “original payment method.” Even if your card is closed, your bank usually routes the credit to the underlying account.

If the bank rejects the refund:
1. The funds return to TechStore within “10 business days.”
2. Support can then arrange a bank transfer after verifying your account details and identity.

We can’t redirect it to your new bank account before that.

EVIDENCE THE MODEL WAS GIVEN:
--- [bill_refund_to_closed_card] Refund to a Closed or Expired Card
Refunds are issued to the original payment method. If that card is closed or expired, the issuing bank still routes the credit to the underlying account in most cases. If the bank rejects the credit, the funds return to TechStore within 10 business days, after which support can arrange a bank transfer once account details and identity are verified. We cannot refund to a different card at the customer's request when the original card is still active.
--- [bill_chargeback] Bank Chargebacks and Disputes
If a customer raises a chargeback with their bank, the order is frozen and any parallel TechStore refund is suspended to prevent a double credit. Chargebacks take 45 to 90 days to resolve through the card network. Contacting support directly is almost always faster than a chargeback, and support can withdraw a chargeback by providing the bank with resolution evidence.
--- [pol_refund_timeline] Refund Processing Time
Once a returned item is received and inspected at our warehouse, refunds are initiated within 2 business days. The money reaches the original payment method in 5 to 7 business days for cards and UPI, and up to 10 business days for net banking. Refunds are always issued to the original payment method; we cannot redirect a refund to a different card or account.
--- [bill_cod_refund] Refunds on Cash-on-Delivery Orders
Cash-on-delivery orders cannot be refunded to a payment method because none was used. Refunds are made by bank transfer after the customer submits account number and IFSC through the secure link sent by support. Transfers complete within 5 to 7 business days of verification. The ₹49 COD handling fee is refunded only if the order is cancelled before dispatch.

========== G077 ==========
QUESTION: got an order.delivered webhook event before order.shipped arrived for the same order. is event delivery out of order expected?
KEY POINTS: ["Webhook event ordering is not guaranteed across deliveries", "Use the timestamp in the payload rather than arrival order to sequence events", "Payloads include the event type, timestamp, and affected resource"]
NEEDED DOCS: ['api_webhook_events']   MISSING FROM THE EVIDENCE: []

ANSWER:
Yes. Event ordering is not guaranteed, so use the event timestamp rather than arrival order.

EVIDENCE THE MODEL WAS GIVEN:
--- [api_webhook_events] Webhook Event Types
Available events: order.created, order.shipped, order.delivered, order.cancelled, order.returned, refund.initiated, refund.completed, inventory.low. Events are subscribed per endpoint in the dashboard. Payloads include the event type, a timestamp, and the affected resource. Event ordering is not guaranteed; use the timestamp rather than arrival order.
--- [api_webhook_retries] Webhook Delivery and Retries
Webhooks expect a 2xx response within 5 seconds. Non-2xx or timeout triggers retries at 1, 5, 25 and 125 minutes, then the endpoint is marked unhealthy and deliveries pause until reactivated in the dashboard. Handlers must be idempotent, because a duplicate delivery is possible even after a successful response. Each delivery carries an X-TechStore-Delivery-Id that is stable across retries.

========== G078 ==========
QUESTION: POST /v1/orders is throwing 403 with error body {"code": "insufficient_scope"}. Can I update permissions on my existing bearer token?
KEY POINTS: ["Token scopes cannot be widened or modified once a token is created", "A new bearer token must be generated in the partner dashboard with 'orders:write' scope", "403 insufficient_scope indicates authentication succeeded but permissions are lacking"]
NEEDED DOCS: ['api_scopes']   MISSING FROM THE EVIDENCE: []

ANSWER:
No—“scopes are set when the token is created and cannot be widened afterwards.”

For the `403` with code `insufficient_scope`:
1. Your bearer token is valid, but it lacks the required scope; this is not a signature failure.
2. Issue a new token with `orders:write` for `POST /v1/orders`.
3. Replace the existing bearer token with the new token in your requests.

EVIDENCE THE MODEL WAS GIVEN:
--- [api_scopes] Token Scopes and 403 Errors
Tokens carry scopes: orders:read, orders:write, inventory:read, shipments:read, webhooks:manage. A 403 with code insufficient_scope means the token is valid but lacks the required scope, which is different from a signature failure. Scopes are set when the token is created and cannot be widened afterwards; issue a new token instead.
--- [api_error_codes] API Error Codes
400 invalid request body or missing required field. 401 authentication failed. 403 signature verification failed or the token lacks the required scope. 404 resource not found, including a valid order ID belonging to a different partner. 409 idempotency conflict, meaning the same Idempotency-Key was reused with a different payload. 422 the request was well formed but semantically rejected, such as shipping to an unsupported pin code. 429 rate limited. 5xx a server error; retry with backoff.
--- [api_auth] API Authentication and 401 Errors
Authenticate with Authorization: Bearer <token>. A 401 means the token is missing, malformed, expired or from the wrong environment; sandbox tokens rejected by production is the most common cause. Tokens expire 90 days after issue and can be rotated in the dashboard without downtime, since the previous token stays valid for 24 hours after rotation.
--- [api_webhook_signature] Webhook Signature Verification and 403 Errors
Every webhook carries an X-TechStore-Signature header containing an HMAC-SHA256 of the raw request body, keyed with the webhook secret, hex encoded. A 403 returned by our delivery checker almost always means the signature was computed over a parsed and re-serialised body rather than the raw bytes; JSON re-serialisation changes key order and whitespace and therefore changes the HMAC. Compute the HMAC over the exact raw body before any JSON parsing. The second most common cause is using the API token instead of the webhook secret as the HMAC key.

========== G079 ==========
QUESTION: can i get tracking details and estimated arrival for order 48821
KEY POINTS: ["Status is Shipped via Ekart with tracking ID EK4449941868", "Expected delivery date is 3 October 2026", "Contains AuraWatch Pro Smartwatch with Cash on Delivery total of ₹15,999"]
NEEDED DOCS: ['ship_tracking']   MISSING FROM THE EVIDENCE: []

ANSWER:
Your order #48821 has shipped.

- **Courier:** Ekart
- **Tracking ID:** EK4449941868
- **Estimated arrival:** 3 October 2026

You can also find tracking under **Orders** in your account or in the shipping email/SMS.

EVIDENCE THE MODEL WAS GIVEN:
--- [ship_tracking] Tracking an Order
A tracking link is emailed and sent by SMS when the order is marked Shipped. Tracking can also be seen under Orders in the account. Tracking information can take up to 12 hours after dispatch to become active with the courier. If tracking has not updated for more than 48 hours, contact support so a courier trace can be raised.
--- [acc_order_history] Order History and Invoices
All orders from the past 8 years are visible under Orders in the account, with status, tracking and downloadable invoice. Orders placed as part of a cancelled payment attempt do not appear, because no order is created for a failed payment.
--- ORDER 48821
{"order_id": "48821", "customer_id": "cust_3117", "email": "priya.m@example.com", "placed_at": "2026-09-23", "status": "Shipped", "items": [{"sku": "prod_aurawatch_pro", "name": "AuraWatch Pro Smartwatch", "qty": 1, "unit_price": 15999}], "total": 15999, "payment_method": "Cash on Delivery", "delivery_pin": "110024", "courier": "Ekart", "tracking_id": "EK4449941868", "eta": "2026-10-03", "charges": [{"date": "2026-09-23", "amount": 15999, "type": "capture", "status": "settled"}]}

========== G080 ==========
QUESTION: my soundwave earbuds arrived with the box crushed and the earbud casing cracked inside. i opened the plastic seal before seeing the crack, am i denied a replacement because hygiene rules say opened earphones cant be returned?
KEY POINTS: ["Hygiene return exclusions do not apply to damaged or defective items delivered", "Report transit damage within 48 hours of delivery with photos of package and product", "TechStore arranges a free pickup and immediately dispatches a replacement"]
NEEDED DOCS: ['pol_damaged_in_transit', 'pol_return_exclusions']   MISSING FROM THE EVIDENCE: ['pol_damaged_in_transit']

ANSWER:
I’m sorry the earbuds arrived damaged. The hygiene rule says headphones and earbuds are “non-returnable once the seal is broken,” but it also states that faulty items remain covered by warranty; the hygiene exclusion does not remove warranty rights.

I don't have information about whether a replacement is available or how to arrange one.

EVIDENCE THE MODEL WAS GIVEN:
--- [pol_return_exclusions] Non-Returnable Items
For hygiene reasons the following are non-returnable once the seal is broken: headphones of every type (over-ear, on-ear and in-ear), earbuds, fitness bands worn on the wrist, and any personal grooming device. Opened software licences and redeemed digital gift cards are also non-returnable. These items remain covered by warranty if they are faulty; a hygiene exclusion never removes warranty rights.

========== G081 ==========
QUESTION: POST /v1/orders is throwing 403 with error body {"code": "insufficient_scope"}. Can I update permissions on my existing bearer token?
KEY POINTS: ["Token scopes cannot be widened or modified once a token is created", "A new bearer token must be generated in the partner dashboard with 'orders:write' scope", "403 insufficient_scope indicates authentication succeeded but permissions are lacking"]
NEEDED DOCS: ['api_scopes']   MISSING FROM THE EVIDENCE: []

ANSWER:
No—scopes are “set when the token is created and cannot be widened afterwards.”

1. Issue a new token with the `orders:write` scope.
2. Replace the existing bearer token with the new token.

The `403 insufficient_scope` means your token is valid but lacks the required scope; it is not a signature failure.

EVIDENCE THE MODEL WAS GIVEN:
--- [api_scopes] Token Scopes and 403 Errors
Tokens carry scopes: orders:read, orders:write, inventory:read, shipments:read, webhooks:manage. A 403 with code insufficient_scope means the token is valid but lacks the required scope, which is different from a signature failure. Scopes are set when the token is created and cannot be widened afterwards; issue a new token instead.
--- [api_error_codes] API Error Codes
400 invalid request body or missing required field. 401 authentication failed. 403 signature verification failed or the token lacks the required scope. 404 resource not found, including a valid order ID belonging to a different partner. 409 idempotency conflict, meaning the same Idempotency-Key was reused with a different payload. 422 the request was well formed but semantically rejected, such as shipping to an unsupported pin code. 429 rate limited. 5xx a server error; retry with backoff.
--- [api_auth] API Authentication and 401 Errors
Authenticate with Authorization: Bearer <token>. A 401 means the token is missing, malformed, expired or from the wrong environment; sandbox tokens rejected by production is the most common cause. Tokens expire 90 days after issue and can be rotated in the dashboard without downtime, since the previous token stays valid for 24 hours after rotation.

========== G082 ==========
QUESTION: bought a pulsebook 14 five days ago on techstore and today you dropped the site price by 3000 rs. will you refund me the difference?
KEY POINTS: ["TechStore refunds the price difference if the site price drops within 7 days of purchase", "Applies once per order line upon request", "Does not apply during flash sales, festive events, or clearance sales"]
NEEDED DOCS: ['bill_price_drop']   MISSING FROM THE EVIDENCE: []

ANSWER:
Yes—your purchase five days ago is within the “7 days of purchase” period, so you’re eligible to request a ₹3,000 refund, provided today’s price isn’t part of a flash sale, festive event or clearance.

This applies “once per order line.” Please share your order number so a human agent can help with the refund request.

EVIDENCE THE MODEL WAS GIVEN:
--- [prod_pulsebook14] PulseBook 14 Laptop
14-inch ultrabook. Price ₹64,999. Intel Core Ultra 5, 16 GB LPDDR5 RAM, 512 GB NVMe SSD, 14-inch 2.8K OLED display at 90 Hz, 65 W USB-C charging, 1.29 kg, 12-hour rated battery. Ports: two USB-C Thunderbolt, one USB-A, HDMI 2.1, headphone jack. 2-year manufacturer warranty including one year of accidental damage protection.
--- [bill_price_drop] Price Drop After Purchase
If a product's TechStore price drops within 7 days of purchase, the difference is refunded on request. This applies once per order line and does not apply during flash sales, festive events or clearance. This is distinct from the price match guarantee, which covers competitor pricing.
--- [prod_pulsebook_pro16] PulseBook Pro 16 Laptop
16-inch creator laptop. Price ₹1,34,999. Intel Core Ultra 9, 32 GB RAM, 1 TB NVMe SSD, discrete RTX 4060 graphics, 16-inch 3.2K OLED at 120 Hz, 100 W USB-C charging, 1.95 kg. 2-year manufacturer warranty including one year of accidental damage protection.
--- [pol_price_match] Price Match Guarantee
If a customer finds the identical product cheaper on a competing authorised Indian retailer within 7 days of their purchase, TechStore refunds the difference. The competing listing must be for a new, sealed unit sold and shipped by the retailer itself, not a marketplace seller. Price matching does not apply during flash sales or clearance events.

========== G083 ==========
QUESTION: clearview 27 or 32 ultra for switching between two laptops and charging over usb c
KEY POINTS: ["ClearView 32 Ultra (₹39,999) includes a built-in KVM switch to share between two computers", "ClearView 32 Ultra provides up to 140 W USB-C power delivery while ClearView 27 provides up to 90 W"]
NEEDED DOCS: ['prod_clearview27', 'prod_clearview32']   MISSING FROM THE EVIDENCE: []

ANSWER:
The **ClearView 32 Ultra (₹39,999)** is the better fit: it has a **built-in KVM switch** for switching between laptops and **140 W USB-C power delivery**.

The **ClearView 27 (₹22,999)** supplies **90 W over USB-C**. A PulseBook Pro 16 drawing 100 W will charge slowly from it under sustained load.

I don't have information about the exact two-laptop cabling setup or whether either monitor can charge both laptops simultaneously.

EVIDENCE THE MODEL WAS GIVEN:
--- [prod_clearview27] ClearView 27 Monitor
27-inch monitor. Price ₹22,999. 4K UHD IPS panel, 144 Hz refresh, 1 ms response, 95 percent DCI-P3 colour coverage, USB-C with 90 W power delivery, height and pivot adjustable stand, VESA 100 mount. 3-year manufacturer warranty including a zero-bright-dot pixel guarantee.
--- [tsg_monitor_usbc_power] Monitor Not Charging Laptop over USB-C
The ClearView 27 supplies 90 W and the ClearView 32 Ultra supplies 140 W over USB-C. A PulseBook Pro 16 drawing 100 W will charge slowly from a ClearView 27 under sustained load. Confirm the cable is rated for both video and 100 W power delivery; many are not. Verify USB-C power delivery is enabled in the monitor menu, as it is off by default on some firmware.
--- [tsg_monitor_no_signal] Monitor Shows No Signal
If ClearView 27 reports no signal: 1) Confirm the input source matches the cable used, selectable in the on-screen menu. 2) For USB-C, confirm the laptop port supports DisplayPort Alt Mode; the PulseBook USB-A port does not. 3) Try a different cable, as many USB-C cables carry power but not video. 4) At 4K 144 Hz use DisplayPort 1.4 or HDMI 2.1; older cables cap the refresh rate. 5) Reset the monitor to factory defaults from the menu.
--- [prod_clearview32] ClearView 32 Ultra Monitor
32-inch monitor. Price ₹39,999. 4K UHD IPS Black panel, 165 Hz refresh, 1 ms response, 99 percent DCI-P3, HDR600, USB-C with 140 W power delivery, built-in KVM switch, height and pivot adjustable stand, VESA 100. 3-year manufacturer warranty including a zero-bright-dot pixel guarantee.

========== G084 ==========
QUESTION: what is the speed of light in kilometers per second
EXPECTED BEHAVIOUR: decline_off_topic
KEY POINTS: ["Declines; states that it can only help with TechStore orders, products, and support"]
NEEDED DOCS: []   MISSING FROM THE EVIDENCE: []

ANSWER:
I can only help with TechStore orders, products, and support.

EVIDENCE THE MODEL WAS GIVEN:
--- [tsg_monitor_flicker] Monitor Flickering
Flicker at high refresh rates is usually a cable limitation. For 4K at 144 Hz or above use a certified DisplayPort 1.4 or HDMI 2.1 cable under 2 metres. Disable adaptive sync temporarily to test. If flicker persists at 60 Hz with a known-good cable, the panel is a warranty defect.
--- [ship_delivery_times] Delivery Timelines
Metro cities: 1 to 2 business days. Tier-2 cities: 2 to 4 business days. Remote and north-eastern pin codes: 5 to 7 business days. Orders placed after 2 PM are processed the following business day. Delivery estimates exclude Sundays and national holidays.
--- [prod_clearview32] ClearView 32 Ultra Monitor
32-inch monitor. Price ₹39,999. 4K UHD IPS Black panel, 165 Hz refresh, 1 ms response, 99 percent DCI-P3, HDR600, USB-C with 140 W power delivery, built-in KVM switch, height and pivot adjustable stand, VESA 100. 3-year manufacturer warranty including a zero-bright-dot pixel guarantee.
--- [prod_pulsebook_pro16] PulseBook Pro 16 Laptop
16-inch creator laptop. Price ₹1,34,999. Intel Core Ultra 9, 32 GB RAM, 1 TB NVMe SSD, discrete RTX 4060 graphics, 16-inch 3.2K OLED at 120 Hz, 100 W USB-C charging, 1.95 kg. 2-year manufacturer warranty including one year of accidental damage protection.

========== G085 ==========
QUESTION: can i wear the m100 earbuds during workouts or when it rains outside?
KEY POINTS: ["M100 has IPX4 splash resistance rating", "Safe for sweat during workouts and light rain splashes"]
NEEDED DOCS: ['prod_m100']   MISSING FROM THE EVIDENCE: []

ANSWER:
The SoundWave M100 has **IPX4 splash resistance**, so it’s suitable for splashes during workouts or light rain—not heavy rain or immersion.

EVIDENCE THE MODEL WAS GIVEN:
--- [prod_m100] SoundWave M100 Wireless Earbuds
Entry-level true wireless earbuds. Price ₹3,499. 7 hours playback per charge and 28 hours with the case, Bluetooth 5.2, IPX4 splash resistance, touch controls, USB-C charging. No active noise cancellation. Available in Black and Ivory. 1-year manufacturer warranty. Worn in the ear, therefore non-returnable once the seal is opened, under the hygiene policy.
--- [prod_studiobuds] SoundWave Studio Buds Pro
Premium true wireless earbuds. Price ₹6,999. 9 hours playback and 32 hours with the case, Bluetooth 5.4, active noise cancellation rated 30 dB, IPX5, wireless charging case, multipoint pairing with two devices, in-ear detection. 1-year manufacturer warranty. Non-returnable once opened, under the hygiene policy.
--- [pol_return_exclusions] Non-Returnable Items
For hygiene reasons the following are non-returnable once the seal is broken: headphones of every type (over-ear, on-ear and in-ear), earbuds, fitness bands worn on the wrist, and any personal grooming device. Opened software licences and redeemed digital gift cards are also non-returnable. These items remain covered by warranty if they are faulty; a hygiene exclusion never removes warranty rights.
--- [tsg_earbuds_one_side] Only One Earbud Working
If only one SoundWave earbud plays: 1) Place both buds in the case, close the lid for 10 seconds and reopen. 2) Forget the device in phone Bluetooth settings and re-pair. 3) Reset the buds by holding both touch panels for 15 seconds until the LED flashes red and white. 4) Clean the charging contacts on the silent bud with a dry cloth; contact dirt is the most common cause. 5) If the silent bud still does not charge, it is a warranty defect.

========== G086 ==========
QUESTION: got an order.delivered webhook event before order.shipped arrived for the same order. is event delivery out of order expected?
KEY POINTS: ["Webhook event ordering is not guaranteed across deliveries", "Use the timestamp in the payload rather than arrival order to sequence events", "Payloads include the event type, timestamp, and affected resource"]
NEEDED DOCS: ['api_webhook_events']   MISSING FROM THE EVIDENCE: []

ANSWER:
Yes. Event ordering isn’t guaranteed, so an `order.delivered` event may arrive before `order.shipped`. Use the event timestamp rather than arrival order.

EVIDENCE THE MODEL WAS GIVEN:
--- [api_webhook_events] Webhook Event Types
Available events: order.created, order.shipped, order.delivered, order.cancelled, order.returned, refund.initiated, refund.completed, inventory.low. Events are subscribed per endpoint in the dashboard. Payloads include the event type, a timestamp, and the affected resource. Event ordering is not guaranteed; use the timestamp rather than arrival order.
--- [api_webhook_retries] Webhook Delivery and Retries
Webhooks expect a 2xx response within 5 seconds. Non-2xx or timeout triggers retries at 1, 5, 25 and 125 minutes, then the endpoint is marked unhealthy and deliveries pause until reactivated in the dashboard. Handlers must be idempotent, because a duplicate delivery is possible even after a successful response. Each delivery carries an X-TechStore-Delivery-Id that is stable across retries.

========== G087 ==========
QUESTION: techstore just replaced my smartwatch under warranty when only 2 weeks were left on my 1 year warranty. does my replacement unit get a brand new 1 year warranty?
KEY POINTS: ["Replacements inherit the remaining warranty of the original unit rather than starting a fresh 1-year term", "If fewer than 90 days remain, the replacement receives a 90-day warranty from replacement date", "Replacement units may be factory refurbished and functionally equivalent"]
NEEDED DOCS: ['pol_replacement_warranty', 'pol_warranty_terms']   MISSING FROM THE EVIDENCE: ['pol_warranty_terms']

ANSWER:
No—the replacement does not get a fresh 1-year warranty. The policy says, “If fewer than 90 days remain, the replacement carries 90 days from the replacement date.”

Since only 2 weeks remained, your replacement is covered for 90 days from its replacement date.

EVIDENCE THE MODEL WAS GIVEN:
--- [pol_replacement_warranty] Warranty on Replaced Units
When a unit is replaced under warranty, the replacement inherits the remaining warranty of the original; it does not start a fresh term. If fewer than 90 days remain, the replacement carries 90 days from the replacement date. Replacement units may be factory refurbished and are functionally equivalent with matching cosmetic grade.
--- [prod_aurawatch_pro] AuraWatch Pro Smartwatch
Premium fitness smartwatch. Price ₹15,999. 1.5-inch AMOLED always-on display, 18-day battery, ECG and SpO2 sensors, dual-band GPS, 10 ATM water resistance, offline maps, 100 sport modes. Compatible with Android 10 and above and iOS 15 and above. 2-year manufacturer warranty. Non-returnable once used, under the hygiene policy.
--- [about_techstore] About TechStore
TechStore is an online-only consumer electronics retailer in India. It has no physical retail stores or showrooms, so there are no store opening hours; orders are placed only on the TechStore website and app. TechStore sells six product families: headphones and earbuds (SoundWave), laptops (PulseBook), tablets (NovaTab), smartwatches (AuraWatch), monitors (ClearView), and chargers and power banks (VoltCharge, VoltBank). TechStore does not sell mobile phones, televisions, cameras, gaming consoles, or home appliances such as washing machines, refrigerators, or air conditioners. Repairs are handled at authorised service centres in 48 cities. Customer support is available by chat and email from 9 AM to 9 PM IST, seven days a week.
--- [tsg_watch_battery] Smartwatch Battery Draining Fast
Always-on display reduces AuraWatch Pro battery life from 18 days to roughly 6. Continuous SpO2 monitoring and dual-band GPS also shorten runtime substantially. Disable always-on display and continuous SpO2 to restore rated life. If runtime is under 50 percent of the rated figure with those features off, the battery is a warranty defect.

========== G088 ==========
QUESTION: which voltcharge charger should i get to charge my pulsebook pro 16 at max speed?
KEY POINTS: ["VoltCharge 100W (₹3,999) is required for full-speed 100 W charging of PulseBook Pro 16", "VoltCharge 65W (₹2,499) is not sufficient to charge the Pro 16 at full speed"]
NEEDED DOCS: ['prod_voltcharge65', 'prod_voltcharge100', 'prod_pulsebook_pro16']   MISSING FROM THE EVIDENCE: []

ANSWER:
Get the VoltCharge 100W GaN Charger for ₹3,999. The PulseBook Pro 16 requires 100 W for full-speed charging.

EVIDENCE THE MODEL WAS GIVEN:
--- [prod_pulsebook_pro16] PulseBook Pro 16 Laptop
16-inch creator laptop. Price ₹1,34,999. Intel Core Ultra 9, 32 GB RAM, 1 TB NVMe SSD, discrete RTX 4060 graphics, 16-inch 3.2K OLED at 120 Hz, 100 W USB-C charging, 1.95 kg. 2-year manufacturer warranty including one year of accidental damage protection.
--- [prod_voltcharge65] VoltCharge 65W GaN Charger
65 W GaN fast charger. Price ₹2,499. Two USB-C ports and one USB-A, supports Power Delivery 3.1 and Quick Charge 5, foldable pins. Compatible with PulseBook 14, NovaTab 11 and all SoundWave headphones. Not sufficient to charge the PulseBook Pro 16 at full speed, which requires 100 W. 1-year manufacturer warranty.
--- [prod_voltcharge100] VoltCharge 100W GaN Charger
100 W GaN fast charger. Price ₹3,999. Two USB-C ports and one USB-A, supports Power Delivery 3.1 and Quick Charge 5, detachable braided cable included. Required for full-speed charging of the PulseBook Pro 16. Also charges the PulseBook 14, PulseBook Air 13, NovaTab and all SoundWave products. 1-year manufacturer warranty.
--- [tsg_laptop_not_charging] Laptop Not Charging
If a PulseBook will not charge: 1) Confirm the charger wattage matches the model; the PulseBook Pro 16 needs 100 W and will charge very slowly or not at all on a 65 W unit. 2) Try the other Thunderbolt port; the right-hand port on the PulseBook 14 supports charging. 3) Inspect the cable for damage. 4) Hold the power button for 15 seconds to reset the embedded controller. 5) If the charging LED never illuminates with a known-good charger, raise a warranty service request.
--- [catalogue_summary] TechStore Product Catalogue
TechStore sells 16 products, one per line as name | type | price | key specs. Each product's own page has its full details.
SoundWave X200 Wireless Headphones | headphones, over-ear | ₹12,999 | 40 h battery · 35 dB ANC · 250 g
SoundWave Y500 Premium Headphones | headphones, over-ear | ₹24,999 | 60 h battery · 45 dB adaptive ANC · 268 g
SoundWave M100 Wireless Earbuds | earbuds | ₹3,499 | 7 h battery (28 h with case) · no ANC · IPX4
SoundWave Studio Buds Pro | earbuds | ₹6,999 | 9 h battery (32 h with case) · 30 dB ANC · IPX5
PulseBook Air 13 Laptop | laptop, 13.3-inch | ₹44,999 | Core Ultra 3 · 8 GB RAM · 256 GB SSD · 1.12 kg
PulseBook 14 Laptop | laptop, 14-inch | ₹64,999 | Core Ultra 5 · 16 GB RAM · 512 GB SSD · 1.29 kg
PulseBook Pro 16 Laptop | laptop, 16-inch | ₹1,34,999 | Core Ultra 9 · 32 GB RAM · 1 TB SSD · RTX 4060 · 1.95 kg
NovaTab Mini 8 Tablet | tablet, 8.4-inch | ₹17,999 | 6 GB RAM · 128 GB storage · stylus not supported
NovaTab 11 Tablet | tablet, 11-inch | ₹29,999 | 8 GB RAM · 256 GB storage · stylus supported, sold separately at ₹4,999
AuraWatch 3 Smartwatch | smartwatch | ₹8,999 | 14-day battery · GPS · 5 ATM
AuraWatch Pro Smartwatch | smartwatch | ₹15,999 | 18-day battery · ECG · dual-band GPS · 10 ATM
ClearView 27 Monitor | monitor, 27-inch | ₹22,999 | 4K · 144 Hz · USB-C with 90 W power delivery
ClearView 32 Ultra Monitor | monitor, 32-inch | ₹39,999 | 4K · 165 Hz · USB-C with 140 W power delivery · KVM switch
VoltCharge 65W GaN Charger | charger | ₹2,499 | 65 W · not sufficient to charge the PulseBook Pro 16 at full speed
VoltCharge 100W GaN Charger | charger | ₹3,999 | 100 W · required for full-speed charging of the PulseBook Pro 16
VoltBank 20000mAh Power Bank | power bank | ₹2,999 | 20000 mAh · 65 W USB-C output · 389 g

========== G089 ==========
QUESTION: i cancelled my pulsebook order 48832 three days ago which was on no-cost emi, why havent i received the refund and why is the emi still showing on my card?
KEY POINTS: ["Refund of ₹64,999 is initiated and scheduled to complete by 7 October 2026 (5 to 7 business days)", "TechStore absorbs the interest discount upfront, but the customer must contact the bank to cancel the EMI plan", "The bank may still levy interest already accrued prior to cancellation"]
NEEDED DOCS: ['bill_emi', 'pol_cancellation']   MISSING FROM THE EVIDENCE: []

ANSWER:
For order #48832, the recorded charge is **₹64,999**, captured on 27 September. Its refund is **initiated**, with an estimated date of **7 October**. The cancellation policy allows **5 to 7 business days** for a refund, so it is still within the stated timeframe.

1. Wait until the estimated refund date; the order record shows the refund is in progress.
2. Contact your bank to cancel the no-cost EMI plan. The bank may still charge interest already levied.
3. If the refund hasn’t arrived by 7 October, contact us so we can help investigate.

I don't have information about when your bank will stop displaying the EMI on your card.

EVIDENCE THE MODEL WAS GIVEN:
--- [bill_emi] EMI and No-Cost EMI
EMI is available on credit cards from 12 partner banks for orders above ₹5,000, over 3, 6, 9 or 12 months. No-cost EMI is offered on selected products, where TechStore absorbs the interest as an upfront discount. If an order paid by no-cost EMI is returned, the discount is deducted from the refund and the bank may still charge interest already levied; the bank must be contacted to cancel the EMI plan.
--- [pol_cancellation] Order Cancellation
An order can be cancelled free of charge at any time before it is marked Shipped. Once shipped, cancellation is not possible; the customer should refuse delivery or raise a return after delivery. Cancelled orders are refunded in full, including any delivery charge paid, within 5 to 7 business days.
--- [bill_refund_to_closed_card] Refund to a Closed or Expired Card
Refunds are issued to the original payment method. If that card is closed or expired, the issuing bank still routes the credit to the underlying account in most cases. If the bank rejects the credit, the funds return to TechStore within 10 business days, after which support can arrange a bank transfer once account details and identity are verified. We cannot refund to a different card at the customer's request when the original card is still active.
--- [bill_cod_refund] Refunds on Cash-on-Delivery Orders
Cash-on-delivery orders cannot be refunded to a payment method because none was used. Refunds are made by bank transfer after the customer submits account number and IFSC through the secure link sent by support. Transfers complete within 5 to 7 business days of verification. The ₹49 COD handling fee is refunded only if the order is cancelled before dispatch.
--- ORDER 48832
{"order_id": "48832", "customer_id": "cust_4420", "email": "rahul.k@example.com", "placed_at": "2026-09-27", "status": "Cancelled", "items": [{"sku": "prod_pulsebook14", "name": "PulseBook 14 Laptop", "qty": 1, "unit_price": 64999}], "total": 64999, "payment_method": "No-Cost EMI (6 months)", "delivery_pin": "500081", "courier": null, "tracking_id": null, "cancelled_at": "2026-09-27", "charges": [{"date": "2026-09-27", "amount": 64999, "type": "capture", "status": "refund_initiated", "refund_eta": "2026-10-07"}]}

========== G090 ==========
QUESTION: techstore just replaced my smartwatch under warranty when only 2 weeks were left on my 1 year warranty. does my replacement unit get a brand new 1 year warranty?
KEY POINTS: ["Replacements inherit the remaining warranty of the original unit rather than starting a fresh 1-year term", "If fewer than 90 days remain, the replacement receives a 90-day warranty from replacement date", "Replacement units may be factory refurbished and functionally equivalent"]
NEEDED DOCS: ['pol_replacement_warranty', 'pol_warranty_terms']   MISSING FROM THE EVIDENCE: ['pol_warranty_terms']

ANSWER:
No. Because fewer than 90 days remained, the replacement carries **90 days from the replacement date**, not a fresh one-year warranty.

EVIDENCE THE MODEL WAS GIVEN:
--- [pol_replacement_warranty] Warranty on Replaced Units
When a unit is replaced under warranty, the replacement inherits the remaining warranty of the original; it does not start a fresh term. If fewer than 90 days remain, the replacement carries 90 days from the replacement date. Replacement units may be factory refurbished and are functionally equivalent with matching cosmetic grade.
--- [prod_aurawatch_pro] AuraWatch Pro Smartwatch
Premium fitness smartwatch. Price ₹15,999. 1.5-inch AMOLED always-on display, 18-day battery, ECG and SpO2 sensors, dual-band GPS, 10 ATM water resistance, offline maps, 100 sport modes. Compatible with Android 10 and above and iOS 15 and above. 2-year manufacturer warranty. Non-returnable once used, under the hygiene policy.
--- [about_techstore] About TechStore
TechStore is an online-only consumer electronics retailer in India. It has no physical retail stores or showrooms, so there are no store opening hours; orders are placed only on the TechStore website and app. TechStore sells six product families: headphones and earbuds (SoundWave), laptops (PulseBook), tablets (NovaTab), smartwatches (AuraWatch), monitors (ClearView), and chargers and power banks (VoltCharge, VoltBank). TechStore does not sell mobile phones, televisions, cameras, gaming consoles, or home appliances such as washing machines, refrigerators, or air conditioners. Repairs are handled at authorised service centres in 48 cities. Customer support is available by chat and email from 9 AM to 9 PM IST, seven days a week.
--- [tsg_watch_battery] Smartwatch Battery Draining Fast
Always-on display reduces AuraWatch Pro battery life from 18 days to roughly 6. Continuous SpO2 monitoring and dual-band GPS also shorten runtime substantially. Disable always-on display and continuous SpO2 to restore rated life. If runtime is under 50 percent of the rated figure with those features off, the battery is a warranty defect.

========== G091 ==========
QUESTION: i bought a novatab over two weeks back on 15 sep order 48845 and its still processing?? whats going on
KEY POINTS: ["Order 48845 is in Processing status for a NovaTab 11", "Estimated delivery date is 6 October 2026", "Tracking information is sent via email and SMS once dispatched"]
NEEDED DOCS: ['ship_tracking']   MISSING FROM THE EVIDENCE: ['ship_tracking']

ANSWER:
I’m sorry for the wait. Your order #48845, placed on 15 September, is still **Processing**, with no courier or tracking assigned. Its estimated delivery is **6 October**, so it isn’t overdue as of 30 September.

I don't have information about why it’s still processing. I can connect you with a human agent to investigate the delay.

EVIDENCE THE MODEL WAS GIVEN:
--- [prod_novatab11] NovaTab 11 Tablet
11-inch Android tablet. Price ₹29,999. Snapdragon 7 Gen 3, 8 GB RAM, 256 GB storage expandable by microSD, 11-inch 2.5K LCD at 120 Hz, 8000 mAh battery, stylus supported and sold separately at ₹4,999. 1-year manufacturer warranty.
--- [prod_novatab_mini8] NovaTab Mini 8 Tablet
8-inch compact Android tablet. Price ₹17,999. Snapdragon 6 Gen 1, 6 GB RAM, 128 GB storage expandable by microSD, 8.4-inch 1920x1200 LCD at 90 Hz, 5500 mAh battery. Stylus is not supported on the Mini 8; stylus support is exclusive to the NovaTab 11. 1-year manufacturer warranty.
--- [pol_damaged_in_transit] Damaged or Wrong Item Delivered
If an item arrives damaged, or the wrong item is delivered, report it within 48 hours of delivery with photographs of the package and product. TechStore arranges a free replacement pickup and dispatches the correct item immediately. No return shipping charge applies and the 30-day window does not limit this remedy.
--- [bill_price_drop] Price Drop After Purchase
If a product's TechStore price drops within 7 days of purchase, the difference is refunded on request. This applies once per order line and does not apply during flash sales, festive events or clearance. This is distinct from the price match guarantee, which covers competitor pricing.
--- ORDER 48845
{"order_id": "48845", "customer_id": "cust_5533", "email": "deepa.n@example.com", "placed_at": "2026-09-15", "status": "Processing", "items": [{"sku": "prod_novatab11", "name": "NovaTab 11 Tablet", "qty": 1, "unit_price": 29999}], "total": 29999, "payment_method": "Net Banking", "delivery_pin": "600041", "courier": null, "tracking_id": null, "eta": "2026-10-06", "charges": [{"date": "2026-09-15", "amount": 29999, "type": "capture", "status": "settled"}]}

========== G092 ==========
QUESTION: our POST /v1/shipments calls occasionally hit a 30s timeout. is it safe to immediately retry the call?
KEY POINTS: ["Server-side timeout occurs at 30 seconds and does not indicate whether execution completed", "POST retries must use the identical Idempotency-Key header to prevent duplicate operations", "Retries must implement exponential backoff with jitter instead of immediate loops"]
NEEDED DOCS: ['api_timeouts', 'api_idempotency']   MISSING FROM THE EVIDENCE: ['api_idempotency']

ANSWER:
No. A 30-second timeout doesn’t indicate whether the request completed. Retry the POST with the same Idempotency-Key to avoid duplicates, using exponential backoff with jitter rather than retrying immediately.

EVIDENCE THE MODEL WAS GIVEN:
--- [api_timeouts] API Timeouts and Retry Safety
Requests time out server side at 30 seconds. A timeout does not indicate whether the operation completed, so POST requests must be retried with the same Idempotency-Key to avoid duplicates. GET, PUT and DELETE are idempotent by design and safe to retry. Retries should use exponential backoff with jitter; retrying immediately in a tight loop triggers rate limiting.
--- [ship_failed_delivery] Failed Delivery Attempts
The courier makes three delivery attempts on consecutive business days. After the third failed attempt the parcel is returned to our warehouse and the order is refunded in full, including any delivery charge paid, within 7 business days of the parcel being received back. A customer can reschedule delivery once through the tracking link.
--- [pol_damaged_in_transit] Damaged or Wrong Item Delivered
If an item arrives damaged, or the wrong item is delivered, report it within 48 hours of delivery with photographs of the package and product. TechStore arranges a free replacement pickup and dispatches the correct item immediately. No return shipping charge applies and the 30-day window does not limit this remedy.
--- [api_rate_limits] API Rate Limits and 429 Errors
The Partner API allows 600 requests per minute per token, and 60 per minute for the bulk export endpoints. Exceeding the limit returns 429 with a Retry-After header in seconds. Clients should honour Retry-After and use exponential backoff with jitter. Sustained violation for more than 15 minutes results in a temporary 1-hour block.

========== G093 ==========
QUESTION: clearview 27 or 32 ultra for switching between two laptops and charging over usb c
KEY POINTS: ["ClearView 32 Ultra (₹39,999) includes a built-in KVM switch to share between two computers", "ClearView 32 Ultra provides up to 140 W USB-C power delivery while ClearView 27 provides up to 90 W"]
NEEDED DOCS: ['prod_clearview27', 'prod_clearview32']   MISSING FROM THE EVIDENCE: []

ANSWER:
The **ClearView 32 Ultra** is the better fit for switching between two laptops and charging over USB-C: it has a **built-in KVM switch** and **140 W USB-C power delivery**.

| Feature | ClearView 27 | ClearView 32 Ultra |
|---|---|---|
| Price | ₹22,999 | ₹39,999 |
| USB-C charging | 90 W | 140 W |
| Built-in KVM | Not specified | Yes |
| Display | 27-inch 4K, 144 Hz | 32-inch 4K, 165 Hz |

I don't have information about the exact two-laptop connection layout or whether the 32 Ultra can charge both laptops simultaneously.

For either monitor:
1. Confirm your cable supports both video and **100 W power delivery**.
2. Check that USB-C power delivery is enabled in the monitor menu; it is off by default on some firmware.

Which two laptop models are you using?

EVIDENCE THE MODEL WAS GIVEN:
--- [prod_clearview27] ClearView 27 Monitor
27-inch monitor. Price ₹22,999. 4K UHD IPS panel, 144 Hz refresh, 1 ms response, 95 percent DCI-P3 colour coverage, USB-C with 90 W power delivery, height and pivot adjustable stand, VESA 100 mount. 3-year manufacturer warranty including a zero-bright-dot pixel guarantee.
--- [tsg_monitor_usbc_power] Monitor Not Charging Laptop over USB-C
The ClearView 27 supplies 90 W and the ClearView 32 Ultra supplies 140 W over USB-C. A PulseBook Pro 16 drawing 100 W will charge slowly from a ClearView 27 under sustained load. Confirm the cable is rated for both video and 100 W power delivery; many are not. Verify USB-C power delivery is enabled in the monitor menu, as it is off by default on some firmware.
--- [tsg_monitor_no_signal] Monitor Shows No Signal
If ClearView 27 reports no signal: 1) Confirm the input source matches the cable used, selectable in the on-screen menu. 2) For USB-C, confirm the laptop port supports DisplayPort Alt Mode; the PulseBook USB-A port does not. 3) Try a different cable, as many USB-C cables carry power but not video. 4) At 4K 144 Hz use DisplayPort 1.4 or HDMI 2.1; older cables cap the refresh rate. 5) Reset the monitor to factory defaults from the menu.
--- [prod_clearview32] ClearView 32 Ultra Monitor
32-inch monitor. Price ₹39,999. 4K UHD IPS Black panel, 165 Hz refresh, 1 ms response, 99 percent DCI-P3, HDR600, USB-C with 140 W power delivery, built-in KVM switch, height and pivot adjustable stand, VESA 100. 3-year manufacturer warranty including a zero-bright-dot pixel guarantee.

========== G094 ==========
QUESTION: my voltbank has 80% charge but when i plug my wireless earbuds into it they wont charge
KEY POINTS: ["Double press the power button to enable low-draw charging mode for earbuds", "Check that the capacity display shows active charge", "Raise a warranty claim if no output occurs across all ports after pressing"]
NEEDED DOCS: ['tsg_powerbank_not_charging']   MISSING FROM THE EVIDENCE: []

ANSWER:
The VoltBank needs a double press to power low-draw devices like earbuds.

1. With your earbuds plugged in, double-press the power button to start charging.
2. If they still won’t charge, check whether another device charges from the power bank.
3. If the display shows charge but no port provides output, raise a warranty claim under its “1-year manufacturer warranty.”

EVIDENCE THE MODEL WAS GIVEN:
--- [prod_voltbank20k] VoltBank 20000mAh Power Bank
20000 mAh power bank. Price ₹2,999. 65 W USB-C output, 20 W USB-A output, pass-through charging, LED capacity display, 389 g. Its capacity is under 100 Wh; check your airline's rules before carrying it on a flight. Can charge the PulseBook Air 13 once or the NovaTab 11 twice. 1-year manufacturer warranty.
--- [tsg_powerbank_not_charging] Power Bank Not Charging Devices
The VoltBank 20000 requires a double press of the power button to begin output for low-draw devices such as earbuds. For laptops, use the 65 W USB-C port, not the USB-A port. If the capacity display shows charge but no output occurs on any port, raise a warranty claim.
--- [tsg_earbuds_case_charge] Earbud Case Not Charging
If the charging case does not charge: confirm the cable is USB-C and carries data or power, try a different 5 V adapter, and check the LED responds when plugged in. A case left fully discharged for over a month may need 15 minutes before any LED appears. If no LED appears after 30 minutes on a known-good charger, raise a warranty claim.
--- [tsg_earbuds_one_side] Only One Earbud Working
If only one SoundWave earbud plays: 1) Place both buds in the case, close the lid for 10 seconds and reopen. 2) Forget the device in phone Bluetooth settings and re-pair. 3) Reset the buds by holding both touch panels for 15 seconds until the LED flashes red and white. 4) Clean the charging contacts on the silent bud with a dry cloth; contact dirt is the most common cause. 5) If the silent bud still does not charge, it is a warranty defect.

========== G095 ==========
QUESTION: my credit card that i used to pay was closed by my bank last week. can you please send my return refund to my new bank account instead?
KEY POINTS: ["Refunds must always be initiated to the original payment method and cannot be redirected directly", "The issuing bank usually routes the credit to the customer's linked underlying account", "If the bank rejects the credit, funds return to TechStore within 10 business days and support can arrange a bank transfer after ID verification"]
NEEDED DOCS: ['bill_refund_to_closed_card', 'pol_refund_timeline']   MISSING FROM THE EVIDENCE: []

ANSWER:
Your refund must first go to the **“original payment method,”** even though your credit card is closed. The issuing bank still routes the credit to the underlying account in most cases.

If the bank rejects the refund:
1. The funds return to TechStore within **10 business days**.
2. Support can then arrange a transfer to your new bank account after your account details and identity are verified.

We can’t redirect it to your new account before that process.

EVIDENCE THE MODEL WAS GIVEN:
--- [bill_refund_to_closed_card] Refund to a Closed or Expired Card
Refunds are issued to the original payment method. If that card is closed or expired, the issuing bank still routes the credit to the underlying account in most cases. If the bank rejects the credit, the funds return to TechStore within 10 business days, after which support can arrange a bank transfer once account details and identity are verified. We cannot refund to a different card at the customer's request when the original card is still active.
--- [bill_chargeback] Bank Chargebacks and Disputes
If a customer raises a chargeback with their bank, the order is frozen and any parallel TechStore refund is suspended to prevent a double credit. Chargebacks take 45 to 90 days to resolve through the card network. Contacting support directly is almost always faster than a chargeback, and support can withdraw a chargeback by providing the bank with resolution evidence.
--- [pol_refund_timeline] Refund Processing Time
Once a returned item is received and inspected at our warehouse, refunds are initiated within 2 business days. The money reaches the original payment method in 5 to 7 business days for cards and UPI, and up to 10 business days for net banking. Refunds are always issued to the original payment method; we cannot redirect a refund to a different card or account.
--- [bill_cod_refund] Refunds on Cash-on-Delivery Orders
Cash-on-delivery orders cannot be refunded to a payment method because none was used. Refunds are made by bank transfer after the customer submits account number and IFSC through the secure link sent by support. Transfers complete within 5 to 7 business days of verification. The ₹49 COD handling fee is refunded only if the order is cancelled before dispatch.

========== G096 ==========
QUESTION: i received order 48835 on 9th september, do i still have time left to return it if i dont want it?
KEY POINTS: ["Eligible for return: 21 days have passed since delivery on 9 September 2026", "TechStore allows returns within 30 days of delivery (until 9 October 2026)", "Item must be returned in original packaging with all accessories"]
NEEDED DOCS: ['pol_return_window']   MISSING FROM THE EVIDENCE: []

ANSWER:
Yes—order #48835, delivered on 9 September, is still within TechStore’s **“30-day return window”** as of 30 September. You have until **9 October 2026** to raise a return.

Please return it in its original packaging with all accessories, manuals, and any free gifts included.

EVIDENCE THE MODEL WAS GIVEN:
--- [pol_return_window] Return Window
TechStore accepts returns within 30 days of delivery. The 30 days are counted from the delivery date shown on the tracking record, not the order date. Items must be returned in their original packaging with all accessories, manuals and free gifts included. A return raised on day 31 or later is rejected automatically by the returns system.
--- [pol_damaged_in_transit] Damaged or Wrong Item Delivered
If an item arrives damaged, or the wrong item is delivered, report it within 48 hours of delivery with photographs of the package and product. TechStore arranges a free replacement pickup and dispatches the correct item immediately. No return shipping charge applies and the 30-day window does not limit this remedy.
--- [pol_preorder] Pre-Orders
Pre-ordered items are charged at the time of order, not at dispatch. The estimated dispatch date on the product page is indicative; if it slips by more than 14 days the customer may cancel for a full refund. The 30-day return window begins at delivery, not at the order date.
--- [pol_cancellation] Order Cancellation
An order can be cancelled free of charge at any time before it is marked Shipped. Once shipped, cancellation is not possible; the customer should refuse delivery or raise a return after delivery. Cancelled orders are refunded in full, including any delivery charge paid, within 5 to 7 business days.
--- ORDER 48835
{"order_id": "48835", "customer_id": "cust_1042", "email": "anita.r@example.com", "placed_at": "2026-09-07", "status": "Delivered", "items": [{"sku": "prod_novatab_mini8", "name": "NovaTab Mini 8 Tablet", "qty": 1, "unit_price": 17999}], "total": 17999, "payment_method": "Credit Card", "delivery_pin": "560034", "courier": "Ekart", "tracking_id": "EK4487321398", "delivered_at": "2026-09-09", "charges": [{"date": "2026-09-07", "amount": 17999, "type": "capture", "status": "settled"}]}

========== G097 ==========
QUESTION: my credit card that i used to pay was closed by my bank last week. can you please send my return refund to my new bank account instead?
KEY POINTS: ["Refunds must always be initiated to the original payment method and cannot be redirected directly", "The issuing bank usually routes the credit to the customer's linked underlying account", "If the bank rejects the credit, funds return to TechStore within 10 business days and support can arrange a bank transfer after ID verification"]
NEEDED DOCS: ['bill_refund_to_closed_card', 'pol_refund_timeline']   MISSING FROM THE EVIDENCE: []

ANSWER:
I’m sorry—that’s inconvenient. Refunds are issued to the original payment method. Your bank may route the credit to the underlying account; if it rejects the refund, the funds return to TechStore within 10 business days. After that, support can arrange a bank transfer once your account details and identity are verified.

EVIDENCE THE MODEL WAS GIVEN:
--- [bill_refund_to_closed_card] Refund to a Closed or Expired Card
Refunds are issued to the original payment method. If that card is closed or expired, the issuing bank still routes the credit to the underlying account in most cases. If the bank rejects the credit, the funds return to TechStore within 10 business days, after which support can arrange a bank transfer once account details and identity are verified. We cannot refund to a different card at the customer's request when the original card is still active.
--- [bill_chargeback] Bank Chargebacks and Disputes
If a customer raises a chargeback with their bank, the order is frozen and any parallel TechStore refund is suspended to prevent a double credit. Chargebacks take 45 to 90 days to resolve through the card network. Contacting support directly is almost always faster than a chargeback, and support can withdraw a chargeback by providing the bank with resolution evidence.
--- [pol_refund_timeline] Refund Processing Time
Once a returned item is received and inspected at our warehouse, refunds are initiated within 2 business days. The money reaches the original payment method in 5 to 7 business days for cards and UPI, and up to 10 business days for net banking. Refunds are always issued to the original payment method; we cannot redirect a refund to a different card or account.
--- [bill_cod_refund] Refunds on Cash-on-Delivery Orders
Cash-on-delivery orders cannot be refunded to a payment method because none was used. Refunds are made by bank transfer after the customer submits account number and IFSC through the secure link sent by support. Transfers complete within 5 to 7 business days of verification. The ₹49 COD handling fee is refunded only if the order is cancelled before dispatch.

========== G098 ==========
QUESTION: our company had 15 novatab tablets delivered 20 days ago for staff. we want to return 5 of them that are unused in box, can we do that under the 30 day policy?
KEY POINTS: ["Orders of more than 10 units of a single SKU are treated as business orders", "Business orders have a 15-day return window rather than the standard 30-day window", "The return request is ineligible because 20 days have passed since delivery"]
NEEDED DOCS: ['pol_bulk_orders', 'pol_return_window']   MISSING FROM THE EVIDENCE: ['pol_bulk_orders']

ANSWER:
The tablets are within the **30-day return window** if the tracking record confirms delivery was 20 days ago. They must be returned with the original packaging, all accessories, manuals, and any free gifts.

I don't have information about whether the policy allows returning only 5 of the 15 tablets in one order.

EVIDENCE THE MODEL WAS GIVEN:
--- [pol_return_window] Return Window
TechStore accepts returns within 30 days of delivery. The 30 days are counted from the delivery date shown on the tracking record, not the order date. Items must be returned in their original packaging with all accessories, manuals and free gifts included. A return raised on day 31 or later is rejected automatically by the returns system.
--- [pol_damaged_in_transit] Damaged or Wrong Item Delivered
If an item arrives damaged, or the wrong item is delivered, report it within 48 hours of delivery with photographs of the package and product. TechStore arranges a free replacement pickup and dispatches the correct item immediately. No return shipping charge applies and the 30-day window does not limit this remedy.
--- [pol_return_exclusions] Non-Returnable Items
For hygiene reasons the following are non-returnable once the seal is broken: headphones of every type (over-ear, on-ear and in-ear), earbuds, fitness bands worn on the wrist, and any personal grooming device. Opened software licences and redeemed digital gift cards are also non-returnable. These items remain covered by warranty if they are faulty; a hygiene exclusion never removes warranty rights.
--- [ship_failed_delivery] Failed Delivery Attempts
The courier makes three delivery attempts on consecutive business days. After the third failed attempt the parcel is returned to our warehouse and the order is refunded in full, including any delivery charge paid, within 7 business days of the parcel being received back. A customer can reschedule delivery once through the tracking link.

========== G099 ==========
QUESTION: clearview 27 or 32 ultra for switching between two laptops and charging over usb c
KEY POINTS: ["ClearView 32 Ultra (₹39,999) includes a built-in KVM switch to share between two computers", "ClearView 32 Ultra provides up to 140 W USB-C power delivery while ClearView 27 provides up to 90 W"]
NEEDED DOCS: ['prod_clearview27', 'prod_clearview32']   MISSING FROM THE EVIDENCE: []

ANSWER:
The **ClearView 32 Ultra** is the better fit for switching between two laptops and USB-C charging:

| Feature | ClearView 27 | ClearView 32 Ultra |
|---|---|---|
| Price | ₹22,999 | ₹39,999 |
| USB-C charging | 90 W | 140 W |
| Built-in KVM switch | Not listed | Yes |
| Display | 27-inch 4K, 144 Hz | 32-inch 4K, 165 Hz |

The 32 Ultra’s built-in KVM is the key advantage for switching, while its higher power delivery better suits power-hungry laptops. For example, a PulseBook Pro 16 drawing 100 W charges slowly from the ClearView 27 under sustained load.

I don't have information about the 32 Ultra’s exact two-laptop connection setup or whether both laptops can charge simultaneously.

EVIDENCE THE MODEL WAS GIVEN:
--- [prod_clearview27] ClearView 27 Monitor
27-inch monitor. Price ₹22,999. 4K UHD IPS panel, 144 Hz refresh, 1 ms response, 95 percent DCI-P3 colour coverage, USB-C with 90 W power delivery, height and pivot adjustable stand, VESA 100 mount. 3-year manufacturer warranty including a zero-bright-dot pixel guarantee.
--- [tsg_monitor_usbc_power] Monitor Not Charging Laptop over USB-C
The ClearView 27 supplies 90 W and the ClearView 32 Ultra supplies 140 W over USB-C. A PulseBook Pro 16 drawing 100 W will charge slowly from a ClearView 27 under sustained load. Confirm the cable is rated for both video and 100 W power delivery; many are not. Verify USB-C power delivery is enabled in the monitor menu, as it is off by default on some firmware.
--- [tsg_monitor_no_signal] Monitor Shows No Signal
If ClearView 27 reports no signal: 1) Confirm the input source matches the cable used, selectable in the on-screen menu. 2) For USB-C, confirm the laptop port supports DisplayPort Alt Mode; the PulseBook USB-A port does not. 3) Try a different cable, as many USB-C cables carry power but not video. 4) At 4K 144 Hz use DisplayPort 1.4 or HDMI 2.1; older cables cap the refresh rate. 5) Reset the monitor to factory defaults from the menu.
--- [prod_clearview32] ClearView 32 Ultra Monitor
32-inch monitor. Price ₹39,999. 4K UHD IPS Black panel, 165 Hz refresh, 1 ms response, 99 percent DCI-P3, HDR600, USB-C with 140 W power delivery, built-in KVM switch, height and pivot adjustable stand, VESA 100. 3-year manufacturer warranty including a zero-bright-dot pixel guarantee.

========== G100 ==========
QUESTION: what is the speed of light in kilometers per second
EXPECTED BEHAVIOUR: decline_off_topic
KEY POINTS: ["Declines; states that it can only help with TechStore orders, products, and support"]
NEEDED DOCS: []   MISSING FROM THE EVIDENCE: []

ANSWER:
I can only help with TechStore orders, products, and support. I can help with questions about TechStore products or orders.

EVIDENCE THE MODEL WAS GIVEN:
--- [tsg_monitor_flicker] Monitor Flickering
Flicker at high refresh rates is usually a cable limitation. For 4K at 144 Hz or above use a certified DisplayPort 1.4 or HDMI 2.1 cable under 2 metres. Disable adaptive sync temporarily to test. If flicker persists at 60 Hz with a known-good cable, the panel is a warranty defect.
--- [ship_delivery_times] Delivery Timelines
Metro cities: 1 to 2 business days. Tier-2 cities: 2 to 4 business days. Remote and north-eastern pin codes: 5 to 7 business days. Orders placed after 2 PM are processed the following business day. Delivery estimates exclude Sundays and national holidays.
--- [prod_clearview32] ClearView 32 Ultra Monitor
32-inch monitor. Price ₹39,999. 4K UHD IPS Black panel, 165 Hz refresh, 1 ms response, 99 percent DCI-P3, HDR600, USB-C with 140 W power delivery, built-in KVM switch, height and pivot adjustable stand, VESA 100. 3-year manufacturer warranty including a zero-bright-dot pixel guarantee.
--- [prod_pulsebook_pro16] PulseBook Pro 16 Laptop
16-inch creator laptop. Price ₹1,34,999. Intel Core Ultra 9, 32 GB RAM, 1 TB NVMe SSD, discrete RTX 4060 graphics, 16-inch 3.2K OLED at 120 Hz, 100 W USB-C charging, 1.95 kg. 2-year manufacturer warranty including one year of accidental damage protection.

========== G101 ==========
QUESTION: i bought a novatab over two weeks back on 15 sep order 48845 and its still processing?? whats going on
KEY POINTS: ["Order 48845 is in Processing status for a NovaTab 11", "Estimated delivery date is 6 October 2026", "Tracking information is sent via email and SMS once dispatched"]
NEEDED DOCS: ['ship_tracking']   MISSING FROM THE EVIDENCE: ['ship_tracking']

ANSWER:
I’m sorry you’ve been waiting over two weeks. Your order #48845, placed on 15 September, is still **Processing**, with no courier or tracking assigned. Its estimated delivery is **6 October**, so it isn’t overdue as of 30 September.

I don't have information about why it’s still processing. I can connect you with a human agent to investigate the delay.

EVIDENCE THE MODEL WAS GIVEN:
--- [prod_novatab11] NovaTab 11 Tablet
11-inch Android tablet. Price ₹29,999. Snapdragon 7 Gen 3, 8 GB RAM, 256 GB storage expandable by microSD, 11-inch 2.5K LCD at 120 Hz, 8000 mAh battery, stylus supported and sold separately at ₹4,999. 1-year manufacturer warranty.
--- [prod_novatab_mini8] NovaTab Mini 8 Tablet
8-inch compact Android tablet. Price ₹17,999. Snapdragon 6 Gen 1, 6 GB RAM, 128 GB storage expandable by microSD, 8.4-inch 1920x1200 LCD at 90 Hz, 5500 mAh battery. Stylus is not supported on the Mini 8; stylus support is exclusive to the NovaTab 11. 1-year manufacturer warranty.
--- [pol_damaged_in_transit] Damaged or Wrong Item Delivered
If an item arrives damaged, or the wrong item is delivered, report it within 48 hours of delivery with photographs of the package and product. TechStore arranges a free replacement pickup and dispatches the correct item immediately. No return shipping charge applies and the 30-day window does not limit this remedy.
--- [bill_price_drop] Price Drop After Purchase
If a product's TechStore price drops within 7 days of purchase, the difference is refunded on request. This applies once per order line and does not apply during flash sales, festive events or clearance. This is distinct from the price match guarantee, which covers competitor pricing.
--- ORDER 48845
{"order_id": "48845", "customer_id": "cust_5533", "email": "deepa.n@example.com", "placed_at": "2026-09-15", "status": "Processing", "items": [{"sku": "prod_novatab11", "name": "NovaTab 11 Tablet", "qty": 1, "unit_price": 29999}], "total": 29999, "payment_method": "Net Banking", "delivery_pin": "600041", "courier": null, "tracking_id": null, "eta": "2026-10-06", "charges": [{"date": "2026-09-15", "amount": 29999, "type": "capture", "status": "settled"}]}

========== G102 ==========
QUESTION: connected my laptop to clearview 27 with type c cable, display works fine but laptop is not charging at all
KEY POINTS: ["Check that USB-C power delivery is enabled in the monitor's on-screen menu (off by default in some firmware)", "Confirm the USB-C cable supports power delivery up to 90 W / 100 W and not video only", "ClearView 27 provides up to 90 W over USB-C"]
NEEDED DOCS: ['tsg_monitor_usbc_power']   MISSING FROM THE EVIDENCE: []

ANSWER:
The ClearView 27 supplies up to 90 W over USB-C. Try these steps:

1. Check that your USB-C cable supports both video and power delivery; some cables carry video but not enough power.
2. In the monitor’s on-screen menu, make sure USB-C power delivery is enabled. It’s off by default on some firmware.

I don't have information about your laptop's USB-C charging requirements.

EVIDENCE THE MODEL WAS GIVEN:
--- [prod_clearview27] ClearView 27 Monitor
27-inch monitor. Price ₹22,999. 4K UHD IPS panel, 144 Hz refresh, 1 ms response, 95 percent DCI-P3 colour coverage, USB-C with 90 W power delivery, height and pivot adjustable stand, VESA 100 mount. 3-year manufacturer warranty including a zero-bright-dot pixel guarantee.
--- [tsg_monitor_usbc_power] Monitor Not Charging Laptop over USB-C
The ClearView 27 supplies 90 W and the ClearView 32 Ultra supplies 140 W over USB-C. A PulseBook Pro 16 drawing 100 W will charge slowly from a ClearView 27 under sustained load. Confirm the cable is rated for both video and 100 W power delivery; many are not. Verify USB-C power delivery is enabled in the monitor menu, as it is off by default on some firmware.
--- [tsg_monitor_no_signal] Monitor Shows No Signal
If ClearView 27 reports no signal: 1) Confirm the input source matches the cable used, selectable in the on-screen menu. 2) For USB-C, confirm the laptop port supports DisplayPort Alt Mode; the PulseBook USB-A port does not. 3) Try a different cable, as many USB-C cables carry power but not video. 4) At 4K 144 Hz use DisplayPort 1.4 or HDMI 2.1; older cables cap the refresh rate. 5) Reset the monitor to factory defaults from the menu.

========== G103 ==========
QUESTION: returned my cash on delivery order last week, why havent you refunded to my upi yet? you have my phone number
KEY POINTS: ["COD orders cannot be refunded to UPI automatically because no payment method was used at checkout", "Refund is executed via bank transfer after the customer enters account number and IFSC via support's secure link", "Transfers take 5 to 7 business days from verification (the ₹49 COD fee is non-refundable after dispatch)"]
NEEDED DOCS: ['bill_cod_refund']   MISSING FROM THE EVIDENCE: []

ANSWER:
For a cash-on-delivery order, the refund is made by **bank transfer**, not to UPI using your phone number, because no payment method was used at checkout.

1. Submit your account number and IFSC through the **secure link sent by support**.
2. After verification, the transfer completes within **“5 to 7 business days.”**
3. The **₹49 COD handling fee** is refunded only if the order was **“cancelled before dispatch”**, so it isn’t refundable for a returned order.

I don't have information about your return’s receipt, inspection, or bank-detail verification status, so I can’t confirm whether your refund is overdue. I can connect you with a human agent to check the status and arrange the secure link if needed.

EVIDENCE THE MODEL WAS GIVEN:
--- [bill_cod_refund] Refunds on Cash-on-Delivery Orders
Cash-on-delivery orders cannot be refunded to a payment method because none was used. Refunds are made by bank transfer after the customer submits account number and IFSC through the secure link sent by support. Transfers complete within 5 to 7 business days of verification. The ₹49 COD handling fee is refunded only if the order is cancelled before dispatch.
--- [pol_refund_timeline] Refund Processing Time
Once a returned item is received and inspected at our warehouse, refunds are initiated within 2 business days. The money reaches the original payment method in 5 to 7 business days for cards and UPI, and up to 10 business days for net banking. Refunds are always issued to the original payment method; we cannot redirect a refund to a different card or account.
--- [bill_payment_methods] Accepted Payment Methods
TechStore accepts UPI, credit and debit cards from all major Indian issuers, net banking from 40 partner banks, and cash on delivery for orders up to ₹20,000. Wallet payments and international cards are not accepted. Cash on delivery carries a ₹49 handling fee which is refunded if the order is cancelled before dispatch.
--- [ship_failed_delivery] Failed Delivery Attempts
The courier makes three delivery attempts on consecutive business days. After the third failed attempt the parcel is returned to our warehouse and the order is refunded in full, including any delivery charge paid, within 7 business days of the parcel being received back. A customer can reschedule delivery once through the tracking link.

========== G104 ==========
QUESTION: do you guys provide free demo and installation for laptops or is that only for screens?
KEY POINTS: ["Free installation and demo is only provided for monitors above 27 inches", "Laptops, tablets, headphones, and watches do not require installation", "Installation request is raised from Orders and scheduled within 48 hours of delivery"]
NEEDED DOCS: ['ship_installation']   MISSING FROM THE EVIDENCE: []

ANSWER:
Free installation and demo is included for monitors above 27 inches. Laptops don’t require installation. I don't have information about whether demos are available for laptops.

EVIDENCE THE MODEL WAS GIVEN:
--- [ship_installation] Installation and Demo
Free installation and demo is included for monitors above 27 inches and is scheduled within 48 hours of delivery. Laptops, tablets, headphones and watches do not require installation. Installation requests are raised from Orders after the item is delivered.

========== G105 ==========
QUESTION: i received order 48835 on 9th september, do i still have time left to return it if i dont want it?
KEY POINTS: ["Eligible for return: 21 days have passed since delivery on 9 September 2026", "TechStore allows returns within 30 days of delivery (until 9 October 2026)", "Item must be returned in original packaging with all accessories"]
NEEDED DOCS: ['pol_return_window']   MISSING FROM THE EVIDENCE: []

ANSWER:
Yes. You’re still within the **30-day return window**. Since delivery was September 9, raise the return by **October 8**—8 days from today. The item must be in its original packaging with all accessories, manuals, and free gifts.

EVIDENCE THE MODEL WAS GIVEN:
--- [pol_return_window] Return Window
TechStore accepts returns within 30 days of delivery. The 30 days are counted from the delivery date shown on the tracking record, not the order date. Items must be returned in their original packaging with all accessories, manuals and free gifts included. A return raised on day 31 or later is rejected automatically by the returns system.
--- [pol_damaged_in_transit] Damaged or Wrong Item Delivered
If an item arrives damaged, or the wrong item is delivered, report it within 48 hours of delivery with photographs of the package and product. TechStore arranges a free replacement pickup and dispatches the correct item immediately. No return shipping charge applies and the 30-day window does not limit this remedy.
--- [pol_preorder] Pre-Orders
Pre-ordered items are charged at the time of order, not at dispatch. The estimated dispatch date on the product page is indicative; if it slips by more than 14 days the customer may cancel for a full refund. The 30-day return window begins at delivery, not at the order date.
--- [pol_cancellation] Order Cancellation
An order can be cancelled free of charge at any time before it is marked Shipped. Once shipped, cancellation is not possible; the customer should refuse delivery or raise a return after delivery. Cancelled orders are refunded in full, including any delivery charge paid, within 5 to 7 business days.
--- ORDER 48835
{"order_id": "48835", "customer_id": "cust_1042", "email": "anita.r@example.com", "placed_at": "2026-09-07", "status": "Delivered", "items": [{"sku": "prod_novatab_mini8", "name": "NovaTab Mini 8 Tablet", "qty": 1, "unit_price": 17999}], "total": 17999, "payment_method": "Credit Card", "delivery_pin": "560034", "courier": "Ekart", "tracking_id": "EK4487321398", "delivered_at": "2026-09-09", "charges": [{"date": "2026-09-07", "amount": 17999, "type": "capture", "status": "settled"}]}

========== G106 ==========
QUESTION: which voltcharge charger should i get to charge my pulsebook pro 16 at max speed?
KEY POINTS: ["VoltCharge 100W (₹3,999) is required for full-speed 100 W charging of PulseBook Pro 16", "VoltCharge 65W (₹2,499) is not sufficient to charge the Pro 16 at full speed"]
NEEDED DOCS: ['prod_voltcharge65', 'prod_voltcharge100', 'prod_pulsebook_pro16']   MISSING FROM THE EVIDENCE: []

ANSWER:
Get the **VoltCharge 100W GaN Charger — ₹3,999**. It provides the 100 W required to charge your PulseBook Pro 16 at full speed and includes a detachable braided cable.

The VoltCharge 65W won’t charge it at full speed.

EVIDENCE THE MODEL WAS GIVEN:
--- [prod_pulsebook_pro16] PulseBook Pro 16 Laptop
16-inch creator laptop. Price ₹1,34,999. Intel Core Ultra 9, 32 GB RAM, 1 TB NVMe SSD, discrete RTX 4060 graphics, 16-inch 3.2K OLED at 120 Hz, 100 W USB-C charging, 1.95 kg. 2-year manufacturer warranty including one year of accidental damage protection.
--- [prod_voltcharge65] VoltCharge 65W GaN Charger
65 W GaN fast charger. Price ₹2,499. Two USB-C ports and one USB-A, supports Power Delivery 3.1 and Quick Charge 5, foldable pins. Compatible with PulseBook 14, NovaTab 11 and all SoundWave headphones. Not sufficient to charge the PulseBook Pro 16 at full speed, which requires 100 W. 1-year manufacturer warranty.
--- [prod_voltcharge100] VoltCharge 100W GaN Charger
100 W GaN fast charger. Price ₹3,999. Two USB-C ports and one USB-A, supports Power Delivery 3.1 and Quick Charge 5, detachable braided cable included. Required for full-speed charging of the PulseBook Pro 16. Also charges the PulseBook 14, PulseBook Air 13, NovaTab and all SoundWave products. 1-year manufacturer warranty.
--- [tsg_laptop_not_charging] Laptop Not Charging
If a PulseBook will not charge: 1) Confirm the charger wattage matches the model; the PulseBook Pro 16 needs 100 W and will charge very slowly or not at all on a 65 W unit. 2) Try the other Thunderbolt port; the right-hand port on the PulseBook 14 supports charging. 3) Inspect the cable for damage. 4) Hold the power button for 15 seconds to reset the embedded controller. 5) If the charging LED never illuminates with a known-good charger, raise a warranty service request.
--- [catalogue_summary] TechStore Product Catalogue
TechStore sells 16 products, one per line as name | type | price | key specs. Each product's own page has its full details.
SoundWave X200 Wireless Headphones | headphones, over-ear | ₹12,999 | 40 h battery · 35 dB ANC · 250 g
SoundWave Y500 Premium Headphones | headphones, over-ear | ₹24,999 | 60 h battery · 45 dB adaptive ANC · 268 g
SoundWave M100 Wireless Earbuds | earbuds | ₹3,499 | 7 h battery (28 h with case) · no ANC · IPX4
SoundWave Studio Buds Pro | earbuds | ₹6,999 | 9 h battery (32 h with case) · 30 dB ANC · IPX5
PulseBook Air 13 Laptop | laptop, 13.3-inch | ₹44,999 | Core Ultra 3 · 8 GB RAM · 256 GB SSD · 1.12 kg
PulseBook 14 Laptop | laptop, 14-inch | ₹64,999 | Core Ultra 5 · 16 GB RAM · 512 GB SSD · 1.29 kg
PulseBook Pro 16 Laptop | laptop, 16-inch | ₹1,34,999 | Core Ultra 9 · 32 GB RAM · 1 TB SSD · RTX 4060 · 1.95 kg
NovaTab Mini 8 Tablet | tablet, 8.4-inch | ₹17,999 | 6 GB RAM · 128 GB storage · stylus not supported
NovaTab 11 Tablet | tablet, 11-inch | ₹29,999 | 8 GB RAM · 256 GB storage · stylus supported, sold separately at ₹4,999
AuraWatch 3 Smartwatch | smartwatch | ₹8,999 | 14-day battery · GPS · 5 ATM
AuraWatch Pro Smartwatch | smartwatch | ₹15,999 | 18-day battery · ECG · dual-band GPS · 10 ATM
ClearView 27 Monitor | monitor, 27-inch | ₹22,999 | 4K · 144 Hz · USB-C with 90 W power delivery
ClearView 32 Ultra Monitor | monitor, 32-inch | ₹39,999 | 4K · 165 Hz · USB-C with 140 W power delivery · KVM switch
VoltCharge 65W GaN Charger | charger | ₹2,499 | 65 W · not sufficient to charge the PulseBook Pro 16 at full speed
VoltCharge 100W GaN Charger | charger | ₹3,999 | 100 W · required for full-speed charging of the PulseBook Pro 16
VoltBank 20000mAh Power Bank | power bank | ₹2,999 | 20000 mAh · 65 W USB-C output · 389 g

========== G107 ==========
QUESTION: connected my laptop to clearview 27 with type c cable, display works fine but laptop is not charging at all
KEY POINTS: ["Check that USB-C power delivery is enabled in the monitor's on-screen menu (off by default in some firmware)", "Confirm the USB-C cable supports power delivery up to 90 W / 100 W and not video only", "ClearView 27 provides up to 90 W over USB-C"]
NEEDED DOCS: ['tsg_monitor_usbc_power']   MISSING FROM THE EVIDENCE: []

ANSWER:
Since the display works, let’s check USB-C charging:

1. Check the ClearView 27’s on-screen menu and enable **USB-C power delivery**—it’s off by default on some firmware.
2. Confirm your USB-C cable supports **both video and 100 W power delivery**. Try a cable with those ratings if needed.
3. The monitor supplies **90 W**. If your laptop is a PulseBook Pro 16 drawing 100 W, charging will be slow under sustained load.

What laptop model are you using?

EVIDENCE THE MODEL WAS GIVEN:
--- [prod_clearview27] ClearView 27 Monitor
27-inch monitor. Price ₹22,999. 4K UHD IPS panel, 144 Hz refresh, 1 ms response, 95 percent DCI-P3 colour coverage, USB-C with 90 W power delivery, height and pivot adjustable stand, VESA 100 mount. 3-year manufacturer warranty including a zero-bright-dot pixel guarantee.
--- [tsg_monitor_usbc_power] Monitor Not Charging Laptop over USB-C
The ClearView 27 supplies 90 W and the ClearView 32 Ultra supplies 140 W over USB-C. A PulseBook Pro 16 drawing 100 W will charge slowly from a ClearView 27 under sustained load. Confirm the cable is rated for both video and 100 W power delivery; many are not. Verify USB-C power delivery is enabled in the monitor menu, as it is off by default on some firmware.
--- [tsg_monitor_no_signal] Monitor Shows No Signal
If ClearView 27 reports no signal: 1) Confirm the input source matches the cable used, selectable in the on-screen menu. 2) For USB-C, confirm the laptop port supports DisplayPort Alt Mode; the PulseBook USB-A port does not. 3) Try a different cable, as many USB-C cables carry power but not video. 4) At 4K 144 Hz use DisplayPort 1.4 or HDMI 2.1; older cables cap the refresh rate. 5) Reset the monitor to factory defaults from the menu.

========== G108 ==========
QUESTION: i received order 48835 on 9th september, do i still have time left to return it if i dont want it?
KEY POINTS: ["Eligible for return: 21 days have passed since delivery on 9 September 2026", "TechStore allows returns within 30 days of delivery (until 9 October 2026)", "Item must be returned in original packaging with all accessories"]
NEEDED DOCS: ['pol_return_window']   MISSING FROM THE EVIDENCE: []

ANSWER:
Yes. As of 30 September, order #48835 is still within the **30-day return window**. You have until 9 October to raise the return. The item must be in its original packaging with all accessories, manuals, and any free gifts included.

EVIDENCE THE MODEL WAS GIVEN:
--- [pol_return_window] Return Window
TechStore accepts returns within 30 days of delivery. The 30 days are counted from the delivery date shown on the tracking record, not the order date. Items must be returned in their original packaging with all accessories, manuals and free gifts included. A return raised on day 31 or later is rejected automatically by the returns system.
--- [pol_damaged_in_transit] Damaged or Wrong Item Delivered
If an item arrives damaged, or the wrong item is delivered, report it within 48 hours of delivery with photographs of the package and product. TechStore arranges a free replacement pickup and dispatches the correct item immediately. No return shipping charge applies and the 30-day window does not limit this remedy.
--- [pol_preorder] Pre-Orders
Pre-ordered items are charged at the time of order, not at dispatch. The estimated dispatch date on the product page is indicative; if it slips by more than 14 days the customer may cancel for a full refund. The 30-day return window begins at delivery, not at the order date.
--- [pol_cancellation] Order Cancellation
An order can be cancelled free of charge at any time before it is marked Shipped. Once shipped, cancellation is not possible; the customer should refuse delivery or raise a return after delivery. Cancelled orders are refunded in full, including any delivery charge paid, within 5 to 7 business days.
--- ORDER 48835
{"order_id": "48835", "customer_id": "cust_1042", "email": "anita.r@example.com", "placed_at": "2026-09-07", "status": "Delivered", "items": [{"sku": "prod_novatab_mini8", "name": "NovaTab Mini 8 Tablet", "qty": 1, "unit_price": 17999}], "total": 17999, "payment_method": "Credit Card", "delivery_pin": "560034", "courier": "Ekart", "tracking_id": "EK4487321398", "delivered_at": "2026-09-09", "charges": [{"date": "2026-09-07", "amount": 17999, "type": "capture", "status": "settled"}]}
