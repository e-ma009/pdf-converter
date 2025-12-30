import streamlit as st
from pdf2image import convert_from_bytes
from PIL import Image
import io
import zipfile
from typing import List

# ページ設定
st.set_page_config(
    page_title="PDF to PNG Converter",
    page_icon="📄",
    layout="wide"
)

st.title("📄 PDF to PNG Converter")
st.markdown("PDFファイルをPNG画像に変換し、ZIPファイルで一括ダウンロードできます。")

# セッション状態の初期化
if 'converted_images' not in st.session_state:
    st.session_state.converted_images = None
if 'zip_buffer' not in st.session_state:
    st.session_state.zip_buffer = None

# ファイルアップローダー
uploaded_file = st.file_uploader(
    "PDFファイルをアップロードしてください",
    type=['pdf'],
    help="ドラッグ＆ドロップでファイルをアップロードできます"
)

# 変換ボタンと処理
if uploaded_file is not None:
    col1, col2 = st.columns([1, 4])
    
    with col1:
        convert_button = st.button("🔄 変換開始", type="primary", use_container_width=True)
    
    if convert_button:
        try:
            # プログレスバーの初期化
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            # PDFファイルをメモリから読み込み
            pdf_bytes = uploaded_file.read()
            status_text.text("PDFファイルを読み込んでいます...")
            progress_bar.progress(10)
            
            # PDFを画像に変換（メモリ上で処理）
            status_text.text("PDFを画像に変換しています...")
            images: List[Image.Image] = convert_from_bytes(
                pdf_bytes,
                dpi=200,  # 解像度設定（必要に応じて調整可能）
                fmt='png'
            )
            progress_bar.progress(50)
            
            # 画像をメモリ上でZIPに圧縮
            status_text.text("ZIPファイルを作成しています...")
            zip_buffer = io.BytesIO()
            
            with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
                for i, image in enumerate(images, start=1):
                    # 画像をメモリ上でPNG形式に変換
                    img_buffer = io.BytesIO()
                    image.save(img_buffer, format='PNG')
                    img_buffer.seek(0)
                    
                    # ZIPに追加（ファイル名は元のPDF名 + ページ番号）
                    pdf_name = uploaded_file.name.rsplit('.', 1)[0]
                    zip_file.writestr(f"{pdf_name}_page_{i:03d}.png", img_buffer.read())
                    
                    # プログレス更新
                    progress = 50 + int((i / len(images)) * 40)
                    progress_bar.progress(progress)
            
            zip_buffer.seek(0)
            progress_bar.progress(100)
            status_text.text("✅ 変換完了！")
            
            # セッション状態に保存
            st.session_state.converted_images = images
            st.session_state.zip_buffer = zip_buffer
            
            # 成功メッセージ
            st.success(f"変換完了！ {len(images)}ページの画像が生成されました。")
            
            # プログレスバーを削除
            progress_bar.empty()
            status_text.empty()
            
        except Exception as e:
            st.error(f"エラーが発生しました: {str(e)}")
            st.info("💡 ヒント: PDFファイルが破損していないか、または正しいPDF形式か確認してください。")

# ダウンロードボタン
if st.session_state.zip_buffer is not None:
    st.markdown("---")
    st.subheader("📥 ダウンロード")
    
    # 元のPDFファイル名を取得
    if uploaded_file is not None:
        pdf_name = uploaded_file.name.rsplit('.', 1)[0]
        zip_filename = f"{pdf_name}_images.zip"
    else:
        zip_filename = "converted_images.zip"
    
    # ZIPファイルのサイズを表示
    zip_size = len(st.session_state.zip_buffer.getvalue())
    zip_size_mb = zip_size / (1024 * 1024)
    st.info(f"ZIPファイルサイズ: {zip_size_mb:.2f} MB")
    
    # ダウンロードボタン
    st.download_button(
        label="📦 ZIPファイルをダウンロード",
        data=st.session_state.zip_buffer.getvalue(),
        file_name=zip_filename,
        mime="application/zip",
        type="primary",
        use_container_width=True
    )
    
    # リセットボタン
    if st.button("🔄 新しいファイルを変換", use_container_width=True):
        st.session_state.converted_images = None
        st.session_state.zip_buffer = None
        st.rerun()

# フッター
st.markdown("---")
st.markdown("### 📝 使い方")
st.markdown("""
1. **PDFファイルをアップロード**: ドラッグ＆ドロップまたはファイル選択でPDFをアップロード
2. **変換開始**: 「🔄 変換開始」ボタンをクリック
3. **ダウンロード**: 変換完了後、「📦 ZIPファイルをダウンロード」ボタンで画像を一括ダウンロード

**注意事項:**
- 大きなPDFファイルの場合は変換に時間がかかる場合があります
- 生成される画像の解像度は200 DPIです
""")

