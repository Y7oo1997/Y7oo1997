# برنامج حساب حركة المنتجات

هذا المشروع يحتوي على برنامج بسيط بلغة Python لحساب:
- **الدخالات**
- **الخارجات**
- **المسترجع**
- **المتبقي في المخزون**
- **تقرير شهري**

## المتطلبات
- Python 3.8+

## طريقة الاستخدام

### 1) تسجيل حركة جديدة
```bash
python3 inventory_calculator.py add --date 2026-02-01 --product "سكر" --type in --quantity 100
python3 inventory_calculator.py add --date 2026-02-03 --product "سكر" --type out --quantity 20
python3 inventory_calculator.py add --date 2026-02-05 --product "سكر" --type return --quantity 5
```

### 2) عرض المتبقي الحالي لكل المنتجات
```bash
python3 inventory_calculator.py stock
```

### 3) عرض تقرير شهر محدد
```bash
python3 inventory_calculator.py month --month 2026-02
```

## أين تحفظ البيانات؟
يتم حفظ جميع الحركات داخل ملف `transactions.csv` تلقائيًا.
