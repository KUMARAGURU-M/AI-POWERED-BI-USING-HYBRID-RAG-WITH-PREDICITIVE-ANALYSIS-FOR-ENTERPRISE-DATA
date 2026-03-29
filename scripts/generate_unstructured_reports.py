import os

REPORTS_DIR = "data/unstructured"
os.makedirs(REPORTS_DIR, exist_ok=True)

reports = {
    "Q1_2023_report.txt": """
Quarter 1 of 2023 showed stable overall performance across most electronics categories.
Laptop and Monitor sales remained consistent, reflecting steady corporate and home-office demand.
Webcam Pro began showing early growth signs, driven by increased adoption of remote work setups.
No major operational or supply chain issues were reported during this quarter.
""",

    "Q2_2023_report.txt": """
During Quarter 2 of 2023, the store experienced moderate growth in overall sales.
Webcam Pro and Router products saw noticeable demand increases due to hybrid work trends.
Mouse and Keyboard sales remained strong, supported by ongoing accessory promotions.
Marketing initiatives contributed positively to customer engagement and conversion rates.
""",

    "Q3_2023_report.txt": """
Quarter 3 of 2023 was one of the strongest performing periods for the business.
Seasonal sales events and online promotions led to higher demand across most products.
Webcam Pro and Headphones recorded significant growth, while Mouse sales peaked due to bundled offers.
The operations team reported smooth logistics and timely inventory replenishment.
""",

    "Q4_2023_report.txt": """
The final quarter of 2023 benefited from festive season demand and year-end discounts.
Headphones and consumer accessories experienced a sharp rise in sales volumes.
Laptop and Monitor demand remained steady, driven by holiday purchases and corporate refresh cycles.
Overall revenue growth exceeded expectations for this quarter.
""",

    "Q1_2024_report.txt": """
Quarter 1 of 2024 began with stable sales performance following the holiday season.
Demand normalized across most products, with consistent Laptop and Printer sales.
Webcam Pro maintained a healthy baseline demand due to continued remote collaboration needs.
No significant market disruptions were observed during this period.
""",

    "Q2_2024_report.txt": """
In Quarter 2 of 2024, the business observed gradual demand growth across key product lines.
Webcam Pro and Router sales increased further, supported by targeted marketing campaigns.
Accessory products such as Mouse and Keyboard continued to perform reliably.
Customer feedback indicated improved satisfaction with product availability.
""",

    "Q3_2024_report.txt": """
Quarter 3 of 2024 delivered strong performance driven by seasonal promotions and digital sales channels.
Webcam Pro once again emerged as a top-performing product.
Headphones and Mouse sales increased due to limited-time bundle offers.
Operational efficiency remained high, with minimal delivery delays reported.
""",

    "Q4_2024_report.txt": """
The final quarter of 2024 marked a high point in annual sales performance.
Festive season demand significantly boosted Headphones, Mouse, and Keyboard sales.
Laptop and Monitor purchases increased due to year-end corporate spending.
The business closed the year with strong financial and operational stability.
"""
}

for filename, content in reports.items():
    with open(os.path.join(REPORTS_DIR, filename), "w", encoding="utf-8") as f:
        f.write(content.strip())

print("✅ Unstructured business reports generated successfully")
print(f"Total reports created: {len(reports)}")
