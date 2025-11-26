from flask import Blueprint, jsonify, request
from .security import handle_errors, spotify_request, get_spotify_token

spotify_bp = Blueprint("spotify",__name__, url_prefix="/spotify")

@spotify_bp.route("/")
def root():
    """Endpoint raiz com informações sobre a API"""
    return jsonify({
        "message": "API de integração com Spotify",
        "endpoints": {
            "/spotify/search/artist/<name>": "Buscar artista por nome",
            "/spotify/search/track/<name>": "Buscar música por nome",
            "/spotify/artist/<artist_id>": "Obter informações de um artista",
            "/spotify/track/<track_id>": "Obter informações de uma música",
            "/spotify/artist/<artist_id>/albums": "Obter álbuns de um artista",
            "/spotify/artist/<artist_id>/top-tracks": "Top músicas de um artista",
            "/spotify/recommendations": "Obter recomendações",
            "/spotify/health": "Health check"
        }
    })

@spotify_bp.get("/search/artist/<name>")
@handle_errors
def search_artist(name):
    """
    Busca artistas pelo nome.
    Query params: ?limit=10
    """
    limit = request.args.get("limit", 10, type=int)
    
    params = {
        "q": name,
        "type": "artist",
        "limit": limit
    }
    
    result = spotify_request("search", params)
    return jsonify(result["artists"])