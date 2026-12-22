FROM nginx:alpine
# Só o site público: material/ e os .md são internos
COPY *.html robots.txt /usr/share/nginx/html/
COPY assets /usr/share/nginx/html/assets
# Ativa a 404 própria (vem comentada na configuração padrão do nginx); o grep faz o build falhar se não ativar
RUN sed -i 's|#error_page  *404 .*|error_page 404 /404.html;|' /etc/nginx/conf.d/default.conf && grep -q '^ *error_page 404 /404.html;' /etc/nginx/conf.d/default.conf
