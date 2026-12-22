# Agendamento: como funciona e como plugar uma ferramenta externa

## Como está hoje (`index.html`)
- O cliente escolhe serviço, dia, horário e informa nome e WhatsApp.
- Ao confirmar, abre o WhatsApp da empresa com o resumo pronto.
- Os horários seguem o `CONFIG.horarios` (topo do script). Não aparecem dias fechados, nem horários com menos de 2 h de antecedência.
- **Limite importante:** o site não sabe quais horários já foram pedidos por outros clientes. Dois clientes podem escolher o mesmo horário. Por isso a empresa confirma pelo WhatsApp. Para bloqueio real entre clientes, use uma das opções abaixo.

Para editar: horários, número de WhatsApp e webhook ficam no objeto `CONFIG` no fim do `index.html`. Os serviços aparecem em dois lugares, na mesma ordem: os cards no HTML (seção "serviços") e os nomes em `CONFIG.servicos`. Os horários também estão escritos no HTML (lista e dados estruturados).

As páginas de serviço e de guia (pastas como `box-de-banheiro/`) são geradas: edite o `paginas.json` e rode `python gerar.py`. Rode também depois de mudar o visual do `index.html`. Ao definir o domínio, preencha `DOMINIO` no `gerar.py` para criar o sitemap. Se usar webhook, libere o domínio dele em `connect-src` no `nginx.conf`.

---

## Opção A: Webhook (Make / Zapier / n8n) + Google Agenda (recomendada)
O site envia cada agendamento (JSON) e a automação cria o evento e avisa o dono.

1. Crie uma conta no **Make.com** (ou Zapier/n8n).
2. Novo cenário, primeiro módulo **Webhooks > Custom webhook**. Copie a URL gerada.
3. No `index.html`, cole a URL em `CONFIG.webhook`.
4. Faça um agendamento de teste no site para o Make aprender os campos: `servico, data, diaSemana, hora, nome, whatsapp, endereco`.
5. Adicione o módulo **Google Calendar > Create an Event**.
   - Título: `{{servico}} - {{nome}}`
   - Início: converta `data` + `hora` (formato dd/MM/yyyy HH:mm) e some a duração do serviço.
   - Descrição: WhatsApp e endereço.
6. (Opcional) Módulo **Gmail > Send an Email** ou WhatsApp Business API para avisar o dono.
7. Ative o cenário.

Para bloquear horários ocupados entre clientes, adicione um segundo webhook que lê o Google Agenda e devolve os horários livres. Isso exige trocar a função `slotsDoDia()` por uma chamada a esse endereço.

## Opção B: Cal.com (mais rápido, sem programar)
1. Crie conta em cal.com e conecte o **Google Calendar**.
2. Crie um tipo de evento por serviço (ex.: "Visita técnica - Box"), com duração e horários de disponibilidade.
3. Ative as perguntas extras: WhatsApp (obrigatório) e endereço.
4. Em **Embed**, copie o código de incorporação inline.
5. No `index.html`, substitua o conteúdo de `<div class="painel">` pelo embed. Remova o script do `CONFIG` que não for mais usado.
6. Vantagem: bloqueia horários ocupados e envia lembretes por e-mail. Desvantagem: o visual é o do Cal.com.

## Opção C: Calendly
Mesmo caminho do Cal.com: conecte o Google Agenda, crie os tipos de evento e cole o widget inline no lugar do painel. O plano gratuito permite 1 tipo de evento.

---

## Lembretes
- Número de WhatsApp: só dígitos, com 55 + DDD. Ex.: `5511999998888`.
- Publicação gratuita: Vercel, Netlify ou GitHub Pages (arraste a pasta).
- Depois de publicar, coloque o link do site no Perfil da Empresa no Google (campo "Site") e o link de agendamento no campo "Agendamentos".
