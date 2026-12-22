FROM nginx:alpine
# Só o site público vai para a pasta servida: material/, contexto e os .md são internos.
# Páginas novas (pastas com index.html, criadas por gerar.py) entram sozinhas.
COPY . /src
RUN cd /src \
 && cp *.html robots.txt /usr/share/nginx/html/ \
 && cp -r assets /usr/share/nginx/html/ \
 && if [ -f sitemap.xml ]; then cp sitemap.xml /usr/share/nginx/html/; fi \
 && for d in */; do if [ -f "${d}index.html" ]; then mkdir -p "/usr/share/nginx/html/$d" && cp "${d}index.html" "/usr/share/nginx/html/$d"; fi; done \
 && cp nginx.conf /etc/nginx/conf.d/default.conf \
 && rm -rf /src /usr/share/nginx/html/50x.html \
 && nginx -t
