import pandas as pd

# Sample data for Surat Jalan
data = {
    'No': [1, 2, 3],
    'Nama Barang': ['Barang A', 'Barang B', 'Barang C'],
    'Jumlah': [10, 20, 15],
    'Satuan': ['pcs', 'kg', 'liter'],
    'Keterangan': ['Good', 'Damaged', 'New']
}

df = pd.DataFrame(data)

# Save to Excel
df.to_excel('sample_surat_jalan.xlsx', index=False)

print("Sample Excel created: sample_surat_jalan.xlsx")
