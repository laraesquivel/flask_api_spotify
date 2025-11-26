from functools import wraps
from datetime import datetime, timedelta
from flask import jsonify, request
import base64
import requests

from .config import CLIENT_ID, CLIENT_SECRET, SPOTIFY_TOKEN_URL, SPOTIFY_API_BASE_URL

token_cache = {
    "access_token": None,
    "expires_at": None
}

def get_spotify_token():
    """
    Obtém o access token do Spotify usando Client Credentials Flow.
    Implementa cache para evitar requisições desnecessárias.
    """
    # Verifica se o token em cache ainda é válido
    if token_cache["access_token"] and token_cache["expires_at"]:
        if datetime.now() < token_cache["expires_at"]:
            return token_cache["access_token"]
    
    # Validação das credenciais
    if not CLIENT_ID or not CLIENT_SECRET:
        raise Exception("CLIENT_ID ou CLIENT_SECRET não configurados")
    
    # Remove espaços em branco e possíveis aspas
    client_id = str(CLIENT_ID).strip().strip('"').strip("'")
    client_secret = str(CLIENT_SECRET).strip().strip('"').strip("'")
    
    # Verifica se as credenciais têm tamanho válido
    if len(client_id) < 10 or len(client_secret) < 10:
        raise Exception(f"Credenciais inválidas. CLIENT_ID tem {len(client_id)} caracteres, CLIENT_SECRET tem {len(client_secret)} caracteres")
    
    # Codifica as credenciais em base64
    credentials = f"{client_id}:{client_secret}"
    credentials_b64 = base64.b64encode(credentials.encode()).decode()
    
    headers = {
        "Authorization": f"Basic {credentials_b64}",
        "Content-Type": "application/x-www-form-urlencoded"
    }
    
    data = {
        "grant_type": "client_credentials"
    }
    
    try:
        response = requests.post(SPOTIFY_TOKEN_URL, headers=headers, data=data)
        
        # Log mais detalhado do erro
        if response.status_code != 200:
            error_info = response.json() if response.content else {}
            error_msg = error_info.get('error_description', error_info.get('error', 'Erro desconhecido'))
            raise Exception(
                f"Spotify retornou erro {response.status_code}: {error_msg}. "
                f"Verifique suas credenciais no arquivo config.py. "
                f"CLIENT_ID começa com: {client_id[:5]}..."
            )
        
        token_data = response.json()
        access_token = token_data["access_token"]
        expires_in = token_data["expires_in"]  # em segundos
        
        # Armazena no cache com margem de segurança de 60 segundos
        token_cache["access_token"] = access_token
        token_cache["expires_at"] = datetime.now() + timedelta(seconds=expires_in - 60)
        
        return access_token
        
    except requests.exceptions.RequestException as e:
        raise Exception(f"Erro ao conectar com Spotify API: {str(e)}")


def spotify_request(endpoint, params=None):
    """
    Faz uma requisição autenticada para a API do Spotify.
    """
    token = get_spotify_token()
    
    headers = {
        "Authorization": f"Bearer {token}"
    }
    
    url = f"{SPOTIFY_API_BASE_URL}/{endpoint}"
    
    try:
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        return response.json()
        
    except requests.exceptions.RequestException as e:
        raise Exception(f"Erro na requisição ao Spotify: {str(e)}")


def handle_errors(f):
    """Decorator para tratamento de erros"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            return f(*args, **kwargs)
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    return decorated_function