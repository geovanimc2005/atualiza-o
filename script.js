// Constante para a URL base do servidor Flask
const API_BASE_URL = 'http://localhost:5000';

// --- Funções de Gerenciamento de Abas ---
function openTab(evt, tabName) {
    let i, tabContent, tabButtons;

    tabContent = document.getElementsByClassName("tab-content");
    for (i = 0; i < tabContent.length; i++) {
        tabContent[i].style.display = "none";
    }

    tabButtons = document.getElementsByClassName("tab-button");
    for (i = 0; i < tabButtons.length; i++) {
        tabButtons[i].className = tabButtons[i].className.replace(" active", "");
    }

    document.getElementById(tabName).style.display = "block";
    evt.currentTarget.className += " active";

    if (tabName === 'list_tab') {
        listQrCodes();
    } else if (tabName === 'data_tab') {
        fetchServerData();
        fetchStatistics();
    }
}

// --- Upload de Excel e Geração de QR Code ---
document.getElementById('excelUploadForm').addEventListener('submit', async function(event) {
    event.preventDefault();

    const uploadMessage = document.getElementById('uploadMessage');
    const generatedQrCodeDetails = document.getElementById('generatedQrCodeDetails');
    const excelFile = document.getElementById('excelFile').files[0];

    if (!excelFile) {
        uploadMessage.textContent = "❌ Por favor, selecione um arquivo Excel.";
        uploadMessage.className = "message error";
        return;
    }

    uploadMessage.textContent = "🔄 Processando arquivo e gerando QR Code...";
    uploadMessage.className = "message info";
    generatedQrCodeDetails.style.display = 'none';

    const formData = new FormData();
    formData.append('excel_file', excelFile);

    try {
        const response = await fetch(`${API_BASE_URL}/upload_and_generate_qr`, {
            method: 'POST',
            body: formData
        });

        const result = await response.json();

        if (response.ok) {
            uploadMessage.textContent = `✅ ${result.message}`;
            uploadMessage.className = "message success";

            document.getElementById('generatedQrId').textContent = result.id;
            document.getElementById('generatedQrFilename').textContent = result.filename;
            document.getElementById('generatedQrType').textContent = result.tipo || 'geral';
            document.getElementById('generatedQrImage').src = `${API_BASE_URL}${result.qrcode_url}`;
            generatedQrCodeDetails.style.display = 'block';

            document.getElementById('excelFile').value = '';
        } else {
            uploadMessage.textContent = `❌ Erro: ${result.error || 'Erro desconhecido'}`;
            uploadMessage.className = "message error";
        }
    } catch (error) {
        uploadMessage.textContent = `❌ Erro de conexão: ${error.message}`;
        uploadMessage.className = "message error";
        console.error("Erro:", error);
    }
});

// --- Registro de Mala Individual ---
document.getElementById('malaRegistrationForm').addEventListener('submit', async function(event) {
    event.preventDefault();
    
    const formData = {
        nome: document.getElementById('passengerName').value,
        cpf: document.getElementById('passengerCPF').value,
        telefone: document.getElementById('passengerPhone').value,
        email: document.getElementById('passengerEmail').value,
        numero_mala: document.getElementById('bagNumber').value,
        cor_mala: document.getElementById('bagColor').value,
        marca: document.getElementById('bagBrand').value,
        tipo_mala: document.getElementById('bagType').value,
        defeito: document.getElementById('bagDefect').value,
        nivel_dano: document.getElementById('damageLevel').value,
        observacoes: document.getElementById('bagObservations').value
    };
    
    const submitButton = this.querySelector('button[type="submit"]');
    const originalText = submitButton.textContent;
    submitButton.textContent = '🔄 Gerando QR Code...';
    submitButton.disabled = true;
    
    try {
        const response = await fetch(`${API_BASE_URL}/register_mala_qrcode`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(formData)
        });
        
        const result = await response.json();
        
        if (response.ok) {
            const resultDiv = document.getElementById('malaQRCodeResult');
            const detailsDiv = document.getElementById('malaQRCodeDetails');
            
            detailsDiv.innerHTML = `
                <div style="background: white; padding: 20px; border-radius: 10px;">
                    <p><strong>🆔 ID da Mala:</strong> ${result.id}</p>
                    <p><strong>👤 Passageiro:</strong> ${formData.nome}</p>
                    <p><strong>🎨 Cor da Mala:</strong> ${formData.cor_mala}</p>
                    <p><strong>🔧 Defeito:</strong> ${formData.defeito}</p>
                    <p><strong>📊 Nível do Dano:</strong> ${formData.nivel_dano}</p>
                    <img src="${API_BASE_URL}${result.qrcode_url}" alt="QR Code da Mala" style="max-width: 200px; margin: 15px auto;">
                    <p><small>✨ QR Code gerado com hash único de identificação</small></p>
                </div>
            `;
            
            resultDiv.style.display = 'block';
            this.reset();
            resultDiv.scrollIntoView({ behavior: 'smooth' });
            
            // Mostra mensagem de sucesso temporária
            const tempMessage = document.createElement('div');
            tempMessage.className = 'message success';
            tempMessage.textContent = '✅ ' + result.message;
            this.appendChild(tempMessage);
            setTimeout(() => tempMessage.remove(), 3000);
            
        } else {
            alert(`❌ Erro ao gerar QR Code: ${result.error}`);
        }
    } catch (error) {
        alert(`❌ Erro de conexão: ${error.message}`);
        console.error('Erro:', error);
    } finally {
        submitButton.textContent = originalText;
        submitButton.disabled = false;
    }
});

// --- Máscaras para CPF e Telefone ---
document.getElementById('passengerCPF').addEventListener('input', function(e) {
    let value = e.target.value.replace(/\D/g, '');
    if (value.length <= 11) {
        value = value.replace(/(\d{3})(\d{3})(\d{3})(\d{2})/, '$1.$2.$3-$4');
        e.target.value = value;
    }
});

document.getElementById('passengerPhone').addEventListener('input', function(e) {
    let value = e.target.value.replace(/\D/g, '');
    if (value.length <= 11) {
        value = value.replace(/(\d{2})(\d{5})(\d{4})/, '($1) $2-$3');
        e.target.value = value;
    }
});

// --- Listagem de QR Codes ---
async function listQrCodes() {
    const qrCodeListDiv = document.getElementById('qrCodeList');
    qrCodeListDiv.innerHTML = '<p class="message info">🔄 Carregando seus QR Codes...</p>';

    try {
        const response = await fetch(`${API_BASE_URL}/list_qrcodes`);
        if (!response.ok) throw new Error(`Erro HTTP! Status: ${response.status}`);
        
        const qrcodes = await response.json();
        qrCodeListDiv.innerHTML = '';

        if (qrcodes.length === 0) {
            qrCodeListDiv.innerHTML = '<p class="message info">📭 Nenhum QR Code gerado ainda.</p>';
            return;
        }

        qrcodes.forEach(qr => {
            const qrItem = document.createElement('div');
            qrItem.className = 'qr-item';
            
            // Ícone baseado no tipo
            const tipoIcon = qr.tipo === 'mala' ? '🧳' : '📄';
            const tipoTexto = qr.tipo === 'mala' ? 'Registro de Mala' : 'QR Code Geral';
            
            qrItem.innerHTML = `
                <div class="qr-item-details">
                    <h4>${tipoIcon} ${tipoTexto}</h4>
                    <p><strong>🆔 ID:</strong> ${qr.id}</p>
                    <p><strong>📁 Arquivo:</strong> ${qr.filename}</p>
                    <p><strong>📅 Gerado em:</strong> ${new Date(qr.created_at).toLocaleString('pt-BR')}</p>
                    <p title="${qr.data_encoded}"><strong>📝 Dados:</strong> ${qr.data_encoded.substring(0, 50)}...</p>
                </div>
                <div class="qr-item-actions">
                    <button class="view-button" onclick="showQrCodeModal('${qr.qrcode_url}')">👁️ Ver</button>
                    <button class="edit-button" onclick="openEditQrCodeModal('${qr.id}')">✏️ Editar</button>
                    <button class="delete-button" onclick="deleteQrCode('${qr.id}')">🗑️ Deletar</button>
                </div>
            `;
            qrCodeListDiv.appendChild(qrItem);
        });

    } catch (error) {
        qrCodeListDiv.innerHTML = `<p class="message error">❌ Erro ao carregar: ${error.message}</p>`;
        console.error("Erro:", error);
    }
}

// --- Visualizar QR Code ---
function showQrCodeModal(imageUrl) {
    window.open(`${API_BASE_URL}${imageUrl}`, '_blank');
}

// --- Deletar QR Code ---
async function deleteQrCode(qrcodeId) {
    if (!confirm(`⚠️ Tem certeza que deseja deletar o QR Code ${qrcodeId}?`)) {
        return;
    }

    try {
        const response = await fetch(`${API_BASE_URL}/delete_qrcode/${qrcodeId}`, {
            method: 'DELETE'
        });

        const result = await response.json();

        if (response.ok) {
            alert('✅ ' + result.message);
            listQrCodes();
        } else {
            alert(`❌ Erro: ${result.error || 'Erro desconhecido'}`);
        }
    } catch (error) {
        alert(`❌ Erro de conexão: ${error.message}`);
        console.error("Erro:", error);
    }
}

// --- Buscar Dados do Servidor ---
async function fetchServerData() {
    const serverDataElement = document.getElementById('server_data');
    serverDataElement.textContent = 'Carregando...';

    try {
        const response = await fetch(`${API_BASE_URL}/dados`);
        if (!response.ok) throw new Error(`Erro HTTP! Status: ${response.status}`);
        
        const data = await response.json();
        serverDataElement.textContent = JSON.stringify(data, null, 2);
    } catch (error) {
        serverDataElement.textContent = `Erro: ${error.message}`;
        console.error("Erro:", error);
    }
}

// --- Buscar Estatísticas ---
async function fetchStatistics() {
    const statsDiv = document.getElementById('systemStats');
    
    try {
        const response = await fetch(`${API_BASE_URL}/estatisticas`);
        if (!response.ok) throw new Error(`Erro HTTP! Status: ${response.status}`);
        
        const stats = await response.json();
        statsDiv.innerHTML = `
            <div style="text-align: center;">
                <h2 style="color: #667eea; font-size: 3em; margin: 10px 0;">${stats.total_qrcodes}</h2>
                <p>Total de QR Codes</p>
                <hr style="margin: 20px 0;">
                <p><strong>🧳 Malas Registradas:</strong> ${stats.total_malas}</p>
                <p><strong>📄 QR Codes Gerais:</strong> ${stats.total_geral}</p>
            </div>
        `;
    } catch (error) {
        statsDiv.innerHTML = `<p class="message error">Erro ao carregar estatísticas</p>`;
        console.error("Erro:", error);
    }
}

// --- Modal de Edição ---
function closeModal(modalId) {
    document.getElementById(modalId).style.display = 'none';
}

async function openEditQrCodeModal(qrcodeId) {
    const modal = document.getElementById('editQrCodeModal');
    const editQrId = document.getElementById('editQrId');
    const editQrData = document.getElementById('editQrData');
    const editMessage = document.getElementById('editMessage');

    editMessage.textContent = '';
    editMessage.className = "message";
    editQrId.textContent = qrcodeId;
    editQrData.value = 'Carregando dados...';
    modal.style.display = 'flex';

    try {
        const response = await fetch(`${API_BASE_URL}/get_qrcode_data/${qrcodeId}`);
        if (!response.ok) throw new Error(`Erro ao buscar dados`);
        
        const data = await response.json();
        editQrData.value = data.data_encoded;
    } catch (error) {
        editMessage.textContent = `❌ Erro: ${error.message}`;
        editMessage.className = "message error";
        editQrData.value = 'Erro ao carregar. Tente novamente.';
    }
}

document.getElementById('saveQrChangesButton').addEventListener('click', async function() {
    const qrcodeId = document.getElementById('editQrId').textContent;
    const new_data_encoded = document.getElementById('editQrData').value;
    const editMessage = document.getElementById('editMessage');

    editMessage.textContent = '🔄 Salvando alterações...';
    editMessage.className = "message info";

    try {
        const response = await fetch(`${API_BASE_URL}/update_qrcode/${qrcodeId}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ new_data_encoded: new_data_encoded })
        });

        const result = await response.json();

        if (response.ok) {
            editMessage.textContent = '✅ ' + result.message;
            editMessage.className = "message success";
            setTimeout(() => {
                closeModal('editQrCodeModal');
                listQrCodes();
            }, 1500);
        } else {
            editMessage.textContent = `❌ Erro: ${result.error || 'Erro desconhecido'}`;
            editMessage.className = "message error";
        }
    } catch (error) {
        editMessage.textContent = `❌ Erro: ${error.message}`;
        editMessage.className = "message error";
        console.error("Erro:", error);
    }
});

// --- Fechar modal ao clicar fora ---
window.onclick = function(event) {
    const modal = document.getElementById('editQrCodeModal');
    if (event.target === modal) {
        modal.style.display = 'none';
    }
}

// --- Inicialização ---
document.addEventListener("DOMContentLoaded", function() {
    document.querySelector(".tab-button.active").click();
    
    // Adiciona listener para tecla ESC fechar modal
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape') {
            document.getElementById('editQrCodeModal').style.display = 'none';
        }
    });
});