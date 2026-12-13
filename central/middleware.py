from django.conf import settings
from django.contrib.auth import login

from .models import Conversa
from .servicos import demo

PAINEL = ("/caixa/", "/metricas/", "/conhecimento/", "/treinar/", "/respostas/", "/configuracoes/", "/operacoes/")


class EntradaDemoMiddleware:
    """Na demonstração, quem abre o painel sem sessão entra sozinho como atendente
    (sem editar base, persona ou limites de IA; isso segue só com a supervisora)."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if (settings.DEMO_MODE and request.method in ("GET", "HEAD") and request.path.startswith(PAINEL)
                and not request.user.is_authenticated):
            conversa_id = request.session.get("conversa_id")
            chave_antiga = request.session.session_key
            login(request, demo.usuario_demo("atendente"), backend="django.contrib.auth.backends.ModelBackend")
            # login() troca a chave da sessão: leva junto o chat de cliente aberto neste navegador.
            if conversa_id:
                Conversa.objects.filter(pk=conversa_id, sessao_chave=chave_antiga).update(
                    sessao_chave=request.session.session_key)
        return self.get_response(request)
