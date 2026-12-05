import streamlit.components.v1 as components
import base64

def st_paste_image(key=None):
    """
    Компонент для вставки изображения из буфера обмена (Ctrl+V).
    Возвращает байты изображения, если картинка вставлена, иначе None.
    """
    html_code = """
    <div id="paste-area" style="border: 2px dashed #4CAF50; padding: 40px; text-align: center; border-radius: 10px; background-color: #f9f9f9; cursor: pointer;">
        <h3 style="color: #333;">Нажмите здесь и нажмите Ctrl+V</h3>
        <p style="color: #666;">(или Cmd+V на Mac), чтобы вставить скриншот</p>
        <div id="preview" style="margin-top: 20px;"></div>
    </div>
    <script>
    const pasteArea = document.getElementById('paste-area');
    const preview = document.getElementById('preview');
    
    // Фокусируемся на элементе при клике
    pasteArea.addEventListener('click', () => {
        pasteArea.focus();
    });

    document.addEventListener('paste', function(e) {
        const items = (e.clipboardData || e.originalEvent.clipboardData).items;
        for (let index in items) {
            const item = items[index];
            if (item.kind === 'file' && item.type.startsWith('image/')) {
                const blob = item.getAsFile();
                const reader = new FileReader();
                reader.onload = function(event) {
                    const base64Data = event.target.result.split(',')[1];
                    preview.innerHTML = `<img src="${event.target.result}" style="max-width: 100%; max-height: 300px; border-radius: 5px;">`;
                    
                    // Отправляем данные в Streamlit
                    window.parent.postMessage({
                        isStreamlitMessage: true,
                        type: "streamlit:setComponentValue",
                        value: base64Data
                    }, "*");
                };
                reader.readAsDataURL(blob);
                break;
            }
        }
    });
    </script>
    """
    # Высота компонента и ключ
    return components.html(html_code, height=350, key=key)
