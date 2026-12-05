import streamlit.components.v1 as components

def st_paste_image():
    """
    Компонент для вставки изображения из буфера обмена (Ctrl+V).
    Возвращает base64 строку изображения, если картинка вставлена, иначе None.
    """
    html_code = """
    <div id="paste-area" style="border: 2px dashed #4CAF50; padding: 40px; text-align: center; border-radius: 10px; background-color: #1E1E1E; cursor: pointer; transition: 0.3s;">
        <h3 style="color: #ffffff; margin-bottom: 5px;">Нажмите здесь и нажмите Ctrl+V</h3>
        <p style="color: #aaaaaa;">(или Cmd+V на Mac), чтобы вставить скриншот</p>
        <div id="preview" style="margin-top: 20px;"></div>
    </div>
    <script>
    const pasteArea = document.getElementById('paste-area');
    const preview = document.getElementById('preview');
    
    // Подсветка при наведении
    pasteArea.addEventListener('mouseover', () => { pasteArea.style.backgroundColor = '#2a2a2a'; });
    pasteArea.addEventListener('mouseout', () => { pasteArea.style.backgroundColor = '#1E1E1E'; });

    document.addEventListener('paste', function(e) {
        const items = (e.clipboardData || e.originalEvent.clipboardData).items;
        for (let index in items) {
            const item = items[index];
            if (item.kind === 'file' && item.type.startsWith('image/')) {
                const blob = item.getAsFile();
                const reader = new FileReader();
                reader.onload = function(event) {
                    const base64Data = event.target.result.split(',')[1];
                    preview.innerHTML = `<img src="${event.target.result}" style="max-width: 100%; max-height: 300px; border-radius: 5px; border: 1px solid #444;">`;
                    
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
    # Убрали key из вызова, так как components.html его не поддерживает
    return components.html(html_code, height=350)
