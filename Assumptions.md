# ASSUMPTIONS.md – P3 Late Delivery Report

**Report date:** 8 December 2026 (considering data up to 11:59:59 PM).

All timestamps are treated as IST since the dataset does not specify a timezone.

## 1. Deadline and On-Time Deliveries

1. I have considered the promised delivery time as inclusive. This means a shipment is on time if it is delivered at or before the promised time (`delivered_at <= promised_by`).

   For example, SF4100 was delivered on 3 December at 23:59, which is exactly its promised deadline. I have counted it as ON TIME because the delivery was made within the promised time.

2. The dataset contains two date formats. For dates written with slashes, I have assumed the format is DD/MM/YYYY.

   For example, SF4101 has the date `04/12/2026 18:30`. I have interpreted this as 4 December 2026 at 6:30 PM. Since its promised deadline was 4 December at 23:59, it is considered ON TIME.

   This interpretation also matches the Indian date format and the other dates in the dataset.

## 2. Holiday Adjustments

3. If a shipment's promised delivery date falls on a holiday declared for that hub, I have moved its deadline to the next non-holiday day, keeping the same time (23:59).

   The reason is that the hub should not be considered late for a deadline that falls on its declared holiday.

   The following shipments have adjusted deadlines:

   - **PNQ-HADP:** SF4004, SF4007, SF4012, SF4027 and SF4102 – deadline moved to 7 December, 23:59.
   - **BLR-KORA:** SF4008, SF4009, SF4020 and SF4022 – deadline moved to 7 December, 23:59.

   For example, SF4102 was delivered on 7 December at 11:00 AM, so it is ON TIME against the adjusted deadline.

   Holiday adjustments are applied only to the hub where the holiday is declared. BLR-WHFD has no holidays listed.

4. A holiday that falls after the original deadline does not change the deadline.

   For example, SF4011 (PNQ-HADP) was promised for 5 December. Since the holiday falls on 6 December, it does not affect this shipment. Its original deadline remains unchanged, and the delivery on 7 December is considered BREACHED.

5. I have kept deliveries recorded on holidays in the report rather than excluding them. The recorded delivery timestamps are treated as valid.

   These include:
   - SF4009 – BLR-KORA, delivered on 6 December at 21:44.
   - SF4010 – PNQ-HADP, delivered on 6 December at 11:51.

   I've also listed these as data notes for clarity. SF4009 remains ON TIME, while SF4010 remains LATE.

## 3. Data Issues

6. SF4103 has an invalid date sequence: its promised deadline is 3 December at 23:59, but the order was created on 4 December at 09:00.

   Since a shipment cannot have a promised delivery deadline before it was even created, I have excluded SF4103 from all calculations and listed it separately under data issues.

   I don't think it would be fair to count this as a delivery breach when the underlying data itself is incorrect.

## 4. Counting and Breach Calculation

7. A shipment is considered BREACHED if it has not been delivered and its adjusted deadline has already passed as of the report date.

   For example, SF4005, SF4015 and SF4017 belong to PNQ-HADP. Their promised date was 3 December, but no delivery timestamp is available. Therefore, they are counted as BREACHED.

8. SF4020 was delivered on 8 December at 20:10. Since the report includes the entire day of 8 December, I have counted it as delivered. However, its adjusted deadline was 7 December at 23:59, so it is still considered BREACHED.

9. I have calculated the total number of shipments due using only valid shipments whose adjusted deadlines fall on or before the report date.

   The due count is calculated as:

   **Due = On-time shipments + Breached shipments**

   After excluding SF4103, all 33 valid shipments are due as of the report date.

10. The breach percentage is calculated using:

    **Breach % = (Breached Shipments / Due Shipments) × 100**

    The final percentage is rounded to one decimal place.

11. While reading `holidays.txt`, I have ignored blank lines and any lines beginning with `#`, since these are comments rather than actual holiday entries.