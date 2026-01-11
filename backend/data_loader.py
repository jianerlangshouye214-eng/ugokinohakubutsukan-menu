import pandas as pd
import os

EXCEL_FILE = "data/メニュー表　呼吸.xlsx"

def load_data():
    """
    Loads the Excel file and returns a list of dictionaries representing the rows.
    Each dictionary contains the columns as keys.
    """
    # Resolve absolute path relative to this file
    base_dir = os.path.dirname(os.path.abspath(__file__))
    file_path = os.path.join(base_dir, EXCEL_FILE)

    if not os.path.exists(file_path):
        print(f"Warning: File not found at {file_path}")
        return []

    try:
        df = pd.read_excel(file_path)
        
        # Clean up column names: remove newlines, strip, etc
        df.columns = [str(col).strip() for col in df.columns]
        
        # We need to handle the structure I saw earlier.
        # It seemed to have some unnamed columns or headers in the first row.
        # Let's inspect the first few rows to find the true header if needed.
        # Based on previous inspection:
        # Row 0 (index) seems to be headers: "部位", "悩み（症状）", "推奨される体操名（ATM）"...
        # But pandas might have picked up "部位・悩み別メニュー一覧" as the header for col 0.
        
        # Let's reload with header=1 if the first row is just a title like "部位・悩み別メニュー一覧"
        # Wait, looking at previous output:
        # Columns: ['部位・悩み別メニュー一覧', 'Unnamed: 1', 'Unnamed: 2', 'Unnamed: 3', 'Unnamed: 4']
        # Row 0 values: ['部位', '悩み（症状）', '推奨される体操名（ATM）', '推奨される施術名', 'ソース内での記載箇所']
        
        # So yes, the actual headers are on row 1 (0-indexed). 
        # So we should read with header=1.
        
        df = pd.read_excel(file_path, header=1)
        
        # Filter out rows that are purely empty or nan
        df = df.dropna(how='all')
        
        # Convert to records
        records = df.to_dict(orient='records')
        
        # Clean up the records to be more readable text for LLM
        cleaned_records = []
        for r in records:
            # Create a string representation for context
            # We want to keep key info: Body Part, Symptom, Exercise, Treatment
            
            # Map known columns specific to this file inspection
            # Based on inspection: '部位', '悩み（症状）', '推奨される体操名（ATM）', '推奨される施術名'
            
            # Helper to safely get value
            def get_val(row, key):
                val = row.get(key)
                return str(val).strip() if pd.notnull(val) else ""

            body_part = get_val(r, '部位')
            symptom = get_val(r, '悩み（症状）')
            exercise = get_val(r, '推奨される体操名（ATM）')
            treatment = get_val(r, '推奨される施術名')
            
            if not body_part and not symptom:
                continue

            # Image Mapping
            image_map = {
                '腹部のコントロール（押し出し・引き込みの探求）': 'abdominal_control',
                '仙骨のバランスと転がり、骨盤時計': 'pelvic_clock',
                'お腹を引っ込める/突き出す呼吸、頭を持ち上げるイメージ': 'head_lift_breathing',
                '風船を移動させる呼吸法、シーソー呼吸': 'seesaw_breathing',
                '脚を長く伸ばす動き、右脚を立てて外側に回転させる動き': 'leg_rotation',
                'かかとの下に手を差し込む動き、足のタップ': 'foot_tap',
                '5つの移行点の観察、脚を頭上に持ってくる屈曲の探求': 'abdominal_control',  # Placeholder using similar
                '丹田への意識集中、三次元呼吸のスキャン': 'abdominal_control', # Placeholder using similar
            }
            
            # Find matching image key (partial match or exact)
            img_filename = "abdominal_control" # Default
            for key, val in image_map.items():
                if key in exercise:
                    img_filename = val
                    break
            
            # We will rely on wildcard matching in the static folder if we didn't rename them perfectly,
            # but for now let's assume we rename them or find them. 
            # Actually, the cp command represented the files with timestamps.
            # We need to find the actual filename in the directory.
            # But simpler is to tell the LLM the base name and let the frontend/backend resolve it? 
            # No, RAG needs text. 
            # Let's just output the base filename we expect, and then we will rename the files in the static folder to match simple names.
            
            entry = (
                f"部位: {body_part}\n"
                f"悩み/症状: {symptom}\n"
                f"推奨体操: {exercise}\n"
                f"画像ファイル名: {img_filename}.png"
            )
            cleaned_records.append(entry)
            
        return cleaned_records

    except Exception as e:
        print(f"Error loading data: {e}")
        return []

if __name__ == "__main__":
    data = load_data()
    print(f"Loaded {len(data)} records.")
    for i, d in enumerate(data[:3]):
        print(f"--- Record {i+1} ---")
        print(d)
