# Cora Confere

Landing da Cora para agências de viagens. Execute os comandos nesta pasta.

- `npm ci` instala as dependências fixadas no lockfile.
- `npm run dev` inicia a prévia local.
- `npm run build` gera os arquivos de publicação em `out/`.
- `npm run lint` verifica o código.
- `npx playwright test` executa os testes de navegador, usando o Google Chrome instalado.

Os cartões de compartilhamento usam URLs absolutas no HTML estático. Defina `SITE_URL` com a URL pública da landing antes de executar o build de publicação. Na Vercel, o build também reconhece o domínio de produção fornecido pela plataforma. Na prévia estática local, a porta padrão é 4173.

A conversa usa dados fictícios. O contato de demonstração abre o WhatsApp do Guiler.

O filme de cabine acompanha o componente Cabin to Sky Film Hero, de Systra Tools. A galeria adapta Airplane Window Gallery. Os prompts originais do projeto estão em `../docs/prompt/components/`. As licenças das fontes acompanham os arquivos em `public/fonts/`.
