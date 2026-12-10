
import streamlit as st
import pandas as pd
from datetime import datetime

st.set_page_config(
    page_title="نظام إدارة المخزون",
    page_icon="📦",
    layout="wide"
)

# تنسيق عربي RTL
st.markdown("""
<style>
html, body, [class*="css"] {
    direction: rtl;
    text-align: right;
}
.block-container {
    padding-top: 2rem;
}
[data-testid="stSidebar"] {
    direction: rtl;
    text-align: right;
}
</style>
""", unsafe_allow_html=True)

# بيانات تجريبية
if "products" not in st.session_state:
    st.session_state.products = [
        {"id": 1, "name": "لابتوب", "category": "إلكترونيات",
         "purchase": 15000.0, "selling": 18000.0, "quantity": 8},
        {"id": 2, "name": "ماوس", "category": "إكسسوارات",
         "purchase": 150.0, "selling": 250.0, "quantity": 3},
        {"id": 3, "name": "كيبورد", "category": "إكسسوارات",
         "purchase": 300.0, "selling": 450.0, "quantity": 12},
        {"id": 4, "name": "شاشة", "category": "إلكترونيات",
         "purchase": 4000.0, "selling": 5000.0, "quantity": 5},
    ]

if "sales" not in st.session_state:
    st.session_state.sales = []

if "next_id" not in st.session_state:
    st.session_state.next_id = 5

st.title("📦 نظام إدارة المخزون")
st.caption("لوحة تجريبية لإدارة المنتجات والمبيعات والمخزون")

page = st.sidebar.radio(
    "القائمة الرئيسية",
    [
        "لوحة التحكم",
        "المنتجات",
        "إضافة منتج",
        "تسجيل بيع",
        "التقارير"
    ]
)

products = st.session_state.products
sales = st.session_state.sales

# لوحة التحكم
if page == "لوحة التحكم":
    st.header("لوحة التحكم")

    total_products = len(products)
    total_quantity = sum(p["quantity"] for p in products)
    low_stock = sum(1 for p in products if p["quantity"] <= 5)
    total_sales = sum(s["total"] for s in sales)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("عدد المنتجات", total_products)
    c2.metric("إجمالي الكميات", total_quantity)
    c3.metric("منتجات منخفضة", low_stock)
    c4.metric("إجمالي المبيعات", f"{total_sales:,.2f} ج.م")

    st.subheader("تنبيهات المخزون")
    low_products = [p for p in products if p["quantity"] <= 5]

    if low_products:
        for p in low_products:
            st.warning(
                f"المنتج: {p['name']} — الكمية المتبقية: {p['quantity']}"
            )
    else:
        st.success("كل المنتجات متوفرة بكميات مناسبة.")

    st.subheader("أحدث المبيعات")
    if sales:
        st.dataframe(
            pd.DataFrame(sales).tail(5),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("لا توجد مبيعات مسجلة حتى الآن.")

# صفحة المنتجات
elif page == "المنتجات":
    st.header("📋 قائمة المنتجات")

    search = st.text_input("ابحث عن منتج بالاسم")
    category = st.selectbox(
        "تصفية حسب القسم",
        ["الكل"] + sorted(set(p["category"] for p in products))
    )

    filtered = products

    if search:
        filtered = [
            p for p in filtered
            if search in p["name"]
        ]

    if category != "الكل":
        filtered = [
            p for p in filtered
            if p["category"] == category
        ]

    if filtered:
        df = pd.DataFrame(filtered)
        df = df.rename(columns={
            "id": "رقم المنتج",
            "name": "اسم المنتج",
            "category": "القسم",
            "purchase": "سعر الشراء",
            "selling": "سعر البيع",
            "quantity": "الكمية"
        })
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("لا توجد منتجات مطابقة للبحث.")

# إضافة منتج
elif page == "إضافة منتج":
    st.header("➕ إضافة منتج جديد")

    with st.form("add_product_form"):
        name = st.text_input("اسم المنتج")
        category = st.text_input("القسم")
        purchase = st.number_input(
            "سعر الشراء", min_value=0.0, step=10.0
        )
        selling = st.number_input(
            "سعر البيع", min_value=0.0, step=10.0
        )
        quantity = st.number_input(
            "الكمية", min_value=0, step=1
        )

        submitted = st.form_submit_button("إضافة المنتج")

        if submitted:
            if not name.strip() or not category.strip():
                st.error("من فضلك اكتب اسم المنتج والقسم.")
            elif selling < purchase:
                st.error("سعر البيع أقل من سعر الشراء.")
            else:
                st.session_state.products.append({
                    "id": st.session_state.next_id,
                    "name": name.strip(),
                    "category": category.strip(),
                    "purchase": purchase,
                    "selling": selling,
                    "quantity": quantity
                })
                st.session_state.next_id += 1
                st.success("تمت إضافة المنتج بنجاح.")
                st.rerun()

# تسجيل بيع
elif page == "تسجيل بيع":
    st.header("🛒 تسجيل عملية بيع")

    available_products = [p for p in products if p["quantity"] > 0]

    if not available_products:
        st.warning("لا توجد منتجات متاحة للبيع.")
    else:
        product_names = [p["name"] for p in available_products]

        selected_name = st.selectbox(
            "اختر المنتج",
            product_names
        )

        selected_product = next(
            p for p in available_products
            if p["name"] == selected_name
        )

        st.write(f"سعر البيع: {selected_product['selling']:,.2f} ج.م")
        st.write(f"الكمية المتاحة: {selected_product['quantity']}")

        quantity = st.number_input(
            "الكمية المطلوبة",
            min_value=1,
            max_value=selected_product["quantity"],
            step=1
        )

        if st.button("تأكيد البيع"):
            total = selected_product["selling"] * quantity
            profit = (
                selected_product["selling"]
                - selected_product["purchase"]
            ) * quantity

            selected_product["quantity"] -= quantity

            st.session_state.sales.append({
                "المنتج": selected_product["name"],
                "الكمية": quantity,
                "total": total,
                "الربح": profit,
                "التاريخ": datetime.now().strftime("%Y-%m-%d %H:%M")
            })

            st.success(
                f"تم تسجيل البيع. إجمالي الفاتورة: {total:,.2f} ج.م"
            )
            st.rerun()

# التقارير
elif page == "التقارير":
    st.header("📊 تقارير المبيعات والأرباح")

    total_revenue = sum(s["total"] for s in sales)
    total_profit = sum(s["الربح"] for s in sales)
    total_operations = len(sales)

    c1, c2, c3 = st.columns(3)
    c1.metric("إجمالي الإيرادات", f"{total_revenue:,.2f} ج.م")
    c2.metric("إجمالي الأرباح", f"{total_profit:,.2f} ج.م")
    c3.metric("عدد عمليات البيع", total_operations)

    if sales:
        report = pd.DataFrame(sales)
        st.subheader("تفاصيل المبيعات")
        st.dataframe(report, use_container_width=True, hide_index=True)

        csv = report.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            "📥 تحميل تقرير Excel-compatible CSV",
            data=csv,
            file_name="sales_report.csv",
            mime="text/csv"
        )
    else:
        st.info("لا توجد مبيعات لعرض تقرير عنها.")

st.sidebar.divider()
st.sidebar.caption("نسخة تجريبية — البيانات مؤقتة")
