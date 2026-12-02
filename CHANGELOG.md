# Changelog

Formato: [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/); versões em [SemVer](https://semver.org/lang/pt-BR/).

## [0.20.3] - 2026-12-01

### Corrigido
- Erro do SkyBoT virava "asteroide conhecido": no fim de 11/2026 o serviço respondia o erro interno
  ("Program received signal SIGBUS…") com HTTP 200, e cada linha do erro contava como um asteroide, o que
  barrou 6 candidatos de 27 a 30/11. Agora só conta linha com as colunas do SkyBoT ("|"); qualquer outra
  coisa é falha do serviço.
- Com o SkyBoT em falha, a ficha consulta a identificação de corpos pequenos da JPL (sb_ident, 1ª passada,
  ~20 s); conferido com o 184591 (2005 QD126), achado a 17″ do ZTF26acaijdy como o SkyBoT tinha achado.
  Se os dois falharem, a ficha diz "não respondeu" (refazer), sem inventar asteroide.

(0.20.2 é o PR #20, do limite de pedidos do TNS.)

## [0.20.1] - 2026-11-15

### Corrigido
- Novidades do TNS travadas: o TNS não publicou o arquivo diário de 2026-11-12 (404, enquanto 11, 13 e 14
  existem) e a verificação, que processa os dias em ordem, parou nele de 13 a 15/11. Agora um dia que ainda
  dá 404 depois de 2 dias é pulado (`novidades_dia_pulado` no log). Com os dados reais, 13 e 14/11 foram
  processados e saíram 2 classificações raras presas (SN 2026afgl IIn, SN 2025agpz SLSN-II).

## [0.20.0] - 2026-11-11

### Corrigido
- Uma fonte fora do ar derrubava a rodada inteira: em 11/11/2026 um HTTP 500 cegou o CacaSN por 7,5 h (19 rodadas,
  02:09-09:41 UTC, o horário dos alertas novos). Agora ZTF e Rubin rodam cada um por si; a falha vai para o log
  (`fonte_falhou`, com a URL quando houver) e os candidatos da fonte que caiu continuam no `resultados.json`
  anterior (o `--enviar` segue achando). Só falha a rodada se todas as fontes caírem.
- Novas anãs: curva plana (variação < 0,3 mag em mais de 20 dias) reprova como fonte constante ou artefato
  (ZTF26acazneg: r 12,33-12,41 por 33 dias, só r, nada no Gaia a 26″, chegou como "7,8 mag de amplitude").

## [0.19.0] - 2026-11-10

### Mudado
- Envio automático mais conservador. Além de nota, noites e ficha sem aviso, agora exige: histórico do ATLAS
  **pronto** e limpo (na fila não conta), |b| >= 15° (longe do plano da Galáxia, `b_min` no tns.json) e
  nenhuma fonte **pontual** do Pan-STARRS DR2 mais brilhante que a detecção + 1 mag a até 1,5″ (estrela
  fraca demais para o Gaia; pontual = PSF - Kron < 0,05). Qualquer serviço fora do ar = não vai sozinho
  (cai na janela). A 1ª AT enviada sozinha (AT 2026ajce, 10/11) saiu com o ATLAS ainda na fila e a b = 10°;
  a fonte do PS1 a 1,2″ é estendida (galáxia compacta), então era provavelmente uma supernova mesmo.

## [0.18.0] - 2026-11-09

### Adicionado
- Envio automático para o caso muito forte (`"envio_automatico": {"nota_min": 22, "noites_min": 2}` no
  tns.json): ZTF, nota >= 22, ficha limpa, sem pendências, sem nenhum aviso (núcleo, histórico do ATLAS) e
  detecções em 2+ noites; vai sem janela e avisa "enviado sozinho". O resto segue pela janela de aprovação.
  Rubin nunca vai sozinho. Motivo: de 31/10 a 08/11 o placar foi 6 enviados × 6 perdidos, todos por falta
  de aprovação a tempo (aiom 23,4 e aiup 22,2 passariam).

### Corrigido
- Histórico do ATLAS nunca chegava: o resultado só era buscado quando a ficha rodava de novo, e as rodadas
  não refazem a ficha (13 pedidos "pendentes" com as tarefas já prontas no servidor). Agora toda rodada
  (inclusive a rápida) recolhe os prontos; pedido sem a data da descoberta ou com mais de 3 dias é esquecido.

## [0.17.0] - 2026-11-07

### Corrigido
- Estrelas de movimento próprio alto viravam "transiente": o Gaia dá a posição de 2016 e a checagem
  procurava só na posição de hoje. Agora o Gaia é buscado num raio de 30″ e cada estrela é projetada até
  a data da detecção (`catalogos.gaia_propagado`). Caso real: ZTF26acctnkb, "nova anã" de mag 13,5, era a
  Gaia DR3 3186021141200137472 (G 13,6, 9,4 pc, 1,57″/ano), a 17″ da posição de 2016 e a 0,06″ da detecção.
- Estrela brilhante em cima do candidato: o raio cresce com o brilho (1,5″ / 2,5″ / 4″) e a estrela
  precisa ser mais brilhante que a detecção + 1 mag (ZTF26acfcgtv: G 15,7 a 1,1″; o raio antigo era 1″).
- Novas anãs: os dois casos agora reprovam (antes, a estrela brilhante só marcava "suspeito"); na ficha
  das supernovas, bloqueiam o envio. VizieR fora do ar só marca falha, não bloqueia.

### Adicionado
- Tipos raros que avisam mesmo sem o CacaSN ter visto o objeto: Ia-CSM, Iax, Ia-SC e II-pec (a SN 2026sqf,
  Ia-CSM, passou sem aviso).

## [0.16.0] - 2026-11-05

### Adicionado
- Histórico longo na ficha: a fotometria forçada do ATLAS (desde 2015) no ponto do candidato. Com 3
  noites ou mais de S/R >= 5 antes da descoberta (fora dos 15 dias anteriores), a ficha avisa "já
  variava antes (AGN ou estrela variável?)"; nunca bloqueia o envio. Precisa de `fotometria.json`
  (`atlas_token`, permissão 600, fora do git).
- Sem esperar a fila do ATLAS (em 05/11/2026 um pedido levou ~40 min): a 1ª ficha enfileira, as
  seguintes conferem; o resultado fica em `atlas_estado.json` e a tarefa é apagada no servidor.

## [0.15.0] - 2026-11-03

### Corrigido
- VizieR (Gaia e VSX): se o CDS (Estrasburgo) não responde, as consultas usam os espelhos (IDIA na
  África do Sul, China-VO e NAOJ no Japão), começando pelo último que respondeu. Com o CDS fora de
  01 a 03/11/2026, o caçador de novas anãs não rodou.
- Novas anãs: se o X-Match do CDS falha, o VSX é conferido objeto por objeto nos espelhos (617
  candidatos em ~5 min). Se algum ficar sem resposta, a rodada continua sem avisar, como antes.

## [0.14.0] - 2026-11-01

### Adicionado
- `--servidor`: servidor local (porta 8799, token em `servidor.json` com permissão 600, Bonjour
  `_cacasn._tcp`) para o app do iPhone. Rotas: `/candidatos` (fora do TNS, acima do limite, com a ficha
  já feita), `/descobertas`, `/eventos` (as notificações do Mac), `/ficha`, `/enviar` e `/ignorar`.
  O envio exige o OID repetido, refaz a ficha na hora e só sai se ela continuar limpa; um envio por vez.
  A chave do TNS nunca sai do Mac.

## [0.13.0] - 2026-10-31

### Adicionado
- `--rapido`: rodada curta para agendar a cada 30 min (alertas dos últimos 2 dias, sem acompanhamento,
  novidades do TNS nem novas anãs), que junta o resultado ao `resultados.json` da rodada completa. Um
  candidato do Rubin avisado às 23:50 de 29/10 virou AT de outro grupo antes da rodada seguinte de 3 h.
- Trava (`.cacasn.lock`): se uma rodada ainda está em andamento, a seguinte é pulada.

## [0.12.0] - 2026-10-31

### Adicionado
- Acompanhamento: além da classificação por espectro, avisa quando o ZTF (ALeRCE) ou o Rubin (Fink)
  detectam de novo um objeto acompanhado, pelos nomes internos que o TNS guarda (ZTF26… e IDs do LSST).
  A última detecção de cada um fica em `acompanhar.json` (`ultimas`); a primeira rodada só grava.

## [0.11.1] - 2026-10-31

### Corrigido
- Rubin: a ficha busca a última não-detecção na fotometria forçada do Fink (`/api/v1/fp`, S/R < 3 numa
  noite anterior, limite = 5 x o erro); sem noite anterior e com "fonte nova" (nada na referência), o
  rascunho usa a informação de arquivo ("Other") e deixa de ficar pendente.
- Gaia: se a TAP da ESA não responde, a ficha usa o espelho do GAVO (`gaia.dr3lite`); Gaia, NED e SkyBoT
  esperam 30 s e tentam 2 vezes (antes uma ficha chegava a 10 min).
- O resumo da ficha diz "não respondeu" quando um serviço falha (antes mostrava "nenhuma fonte").
- Filtros u/r/y do LSST (160/162/165) conferidos no formulário do TNS: saiu a pendência de "IDs inferidos".

## [0.11.0] - 2026-10-30

### Adicionado
- `--ficha OID`: checagens antes de reportar, todas fora do CDS (que derrubava SIMBAD e VizieR):
  TNS a 5", Gaia DR3 pela TAP da ESA (paralaxe > 5 sigma = estrela), SkyBoT na hora da detecção, galáxia
  hospedeira e redshift no NED (com magnitude absoluta) e a última não-detecção do ZTF na ALeRCE (a mais
  profunda da última noite). Recusa com uma detecção só e avisa quando o objeto está no núcleo da galáxia.
- `--enviar OID` (e `--sandbox`): envia o relatório pela API do TNS (`api/set/bulk-report`), lê a
  resposta (`api/get/bulk-report-reply`) e passa a acompanhar o AT novo; só envia depois que o usuário
  digita o OID. Com `"aprovar_por_dialogo": true` no `tns.json`, o `--avisar` abre uma janela do macOS
  ("Depois" / "Enviar ao TNS") para cada candidato novo do ZTF com a ficha limpa; sem clique, nada sai.

### Mudado
- O rascunho leva a última não-detecção (o TNS recusa sem ela) e a galáxia hospedeira nas observações;
  sem a não-detecção, aparece como pendência.

## [0.10.0] - 2026-10-25

### Adicionado
- Caçador de novas anãs (`--novas-anas`, e também em toda rodada com `--avisar`): candidatos CV/Nova dos
  classificadores de curva da ALeRCE (60 dias), fora do TNS (índice local, 3") e do VSX (um único
  cruzamento em lote no CDS X-Match, 5"); aprova quem tem >= 90% de detecções positivas, amplitude >= 2 mag,
  >= 4 detecções, duração <= 40 dias e g-r <= 1. Fonte Gaia DR3 brilhante a 1" marca "suspeito".
  Grava `novas_anas.json` e `novas_anas.html`, avisa uma vez por objeto (`novas_anas_estado.json`) e
  `--rascunho OID` também gera o rascunho do TNS com "likely dwarf nova outburst". Se o X-Match falhar,
  a rodada não avisa nada. O método achou 3 inéditas em 25/10/2026 (AT 2026agtu/agtv/agtw).

## [0.9.1] - 2026-10-24

### Corrigido
- Limite da ALeRCE (HTTP 429) em rodadas grandes descartava candidatos (452 de 2.777 numa busca de 30-120
  dias): agora respeita o `Retry-After` (ou espera 15/30/60 s), faz uma 2ª passada para quem falhou e usa
  4 consultas em paralelo em vez de 6.

## [0.9.0] - 2026-10-24

### Adicionado
- Busca local no TNS: o arquivo completo de objetos públicos (~211 mil, baixado no máximo uma vez por dia)
  é indexado por declinação e consultado em milissegundos (2.777 candidatos em 0,8 s, contra ~1,5 h pela
  API a uma busca a cada 6,5 s). A API só confirma o "não está" de quem tem nota de alarme, porque o
  arquivo é da meia-noite UTC.

## [0.8.0] - 2026-10-24

### Adicionado
- `--a-partir N`: pula os N dias mais recentes, para procurar no passado (ex.: `--dias 120 --a-partir 30`).
  Objeto antigo nunca reportado ainda pode ser reportado; o TNS registra a data da primeira detecção.
- Paginação da ALeRCE (antes vinham só os 500 primeiros).

## [0.7.1] - 2026-10-24

### Adicionado
- Novidades do dia em andamento: o arquivo diário do TNS só sai depois que o dia fecha, então cada rodada
  também busca na API (`public_timestamp`) as classificações desde a rodada anterior.
- Um objeto nunca é avisado duas vezes (nem pelo dia em andamento e depois pelo arquivo diário).

## [0.7.0] - 2026-10-24

### Adicionado
- Novidades do TNS sem email: arquivo diário de mudanças do TNS, resumo em `novidades.md` e aviso quando
  um candidato visto pelo CacaSN é classificado ou aparece um tipo raro.

## [0.6.0] - 2026-10-24

### Adicionado
- `--acompanhar NOME`: acompanha objetos do TNS e avisa quando forem classificados (lido da API, sem email).
- Cache do TNS (`tns_cache.json`) para objetos já reportados.

### Mudado
- Janela padrão de 21 dias (os dois objetos descobertos em 24/10/2026, AT 2026agsv e AT 2026agsw, tinham
  16–20 dias quando a nota ficou alta).
- No ZTF o TNS só é consultado de nota 15 para cima (no teste de 30 dias todos os alarmes estavam acima).
- Disjuntor para o VizieR fora do ar.

## [0.5.0] - 2026-10-23

### Adicionado
- `--rascunho OID`: relatório de descoberta (AT report) no formato de envio em lote do TNS 2.0, com
  fotometria e IDs de fonte/câmera/filtro do TNS. Só gera o arquivo; nunca envia.
- Curva de luz completa do Fink para os 30 melhores do Rubin e velocidade de subida (mag/dia por filtro)
  nos motivos.
- Curva com mais de 60 dias perde 5 pontos (os reportados ao TNS em julho tinham até 18 dias).

## [0.4.0] - 2026-10-23

### Adicionado
- Fonte Rubin (LSST) via o broker Fink (`--fonte ztf|rubin|ambas`), com nota própria medida contra o TNS
  (AUC 0.895 numa metade de teste), recortes, curva de luz e links para o portal do Fink.
- Fração do brilho que é nova (diferença contra referência) na nota do Rubin.
- Checagem no VSX (variáveis conhecidas) e, para o Rubin, no histórico do ZTF, para os candidatos do topo.
- Vigilância do fluxo do Rubin: avisa uma vez quando os alertas voltam (parados desde 14/07/2026).

### Corrigido
- O Fink responde 500 a datas em MJD: a busca usa ISO.

## [0.3.0] - 2026-10-23

### Adicionado
- Pacote `caca_sn` (`python -m caca_sn`, comando `cacasn`); `cacasn.py` continua como lançador.
- Log estruturado em JSON (structlog; cai no `logging` padrão se não estiver instalado) e Sentry opcional via `SENTRY_DSN`.
- Credenciais do TNS também por variáveis de ambiente (`TNS_BOT_ID`, `TNS_BOT_NAME`, `TNS_API_KEY`).
- CI (testes em 3.9 e 3.12, ruff, mypy, pip-audit, build do Docker), release por tag, Dependabot, `uv.lock`.
- Dockerfile, devcontainer, `.env.example`, CONTRIBUTING.

### Corrigido
- Objeto sem coordenada derrubava o relatório inteiro; agora é descartado.

## [0.2.0] - 2026-10-23

### Adicionado
- Classificador 2025 (beta) da ALeRCE e histórico de detecções na nota (AUC 0.96 contra o que foi reportado ao TNS).
- Alarme `--avisar` para candidato fora do TNS com nota ≥ 18.
- Testes offline com as APIs simuladas.

### Corrigido
- Travava sem salvar quando um candidato só tinha detecções negativas.
- "Subindo de brilho" comparava filtros diferentes.
- Gaia fora do ar era tratado como "não é estrela".
- `distnr = -999` (sem fonte) virava "no centro de uma fonte".
- Gravação de JSON atômica; novas tentativas com espera crescente; User-Agent identificado.

## [0.1.0] - 2026-10-22

### Adicionado
- Primeira versão: candidatos da ALeRCE, recortes, curva de brilho, checagem Gaia e TNS, `report.html`.
