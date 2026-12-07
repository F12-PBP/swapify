from rest_framework.authentication import (
    SessionAuthentication,
    TokenAuthentication,
    get_authorization_header,
)


class TokenOrCookieAuthentication(TokenAuthentication):
    """Authenticate native clients by header and browsers by an HttpOnly cookie."""

    def authenticate(self, request):
        if get_authorization_header(request):
            return super().authenticate(request)
        token = request.COOKIES.get("swapify_token")
        if not token:
            return None
        SessionAuthentication().enforce_csrf(request)
        return self.authenticate_credentials(token)
