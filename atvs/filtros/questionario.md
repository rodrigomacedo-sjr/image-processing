# Questionário: Filtros Espaciais de Suavização

### 1. Ao aplicar o filtro da Média em uma imagem com ruído Sal e Pimenta, o ruído foi eliminado ou apenas suavizado (borrado)? Explique por que a Mediana apresenta um desempenho superior neste caso específico.
* O filtro da Média apenas suaviza (borra) o ruído. Isso ocorre porque ele calcula a média aritmética de toda a vizinhança, o que acaba diluindo e espalhando os valores extremos (0 e 255) do ruído pela imagem.
* A Mediana tem desempenho superior porque ela ordena os valores capturados pela máscara e substitui o pixel pelo valor central. Como o Sal e Pimenta se manifesta em picos extremos (branco e preto), esses valores ficam nas pontas do array ordenado e são completamente ignorados na seleção.

### 2. Qual filtro apresentou o melhor equilíbrio entre redução de ruído e preservação de detalhes para a imagem corrompida com ruído Gaussiano? Justifique sua escolha baseada na distribuição dos pesos do kernel.
* O Filtro Gaussiano apresenta o melhor equilíbrio.
* Ele atua como uma média ponderada onde o maior peso é sempre aplicado ao pixel central, diminuindo progressivamente em direção às extremidades do kernel. Diferente da média simples (onde os pesos são iguais), essa distribuição normal proporciona uma suavização mais delicada que preserva significativamente melhor as fronteiras e detalhes dos objetos.

### 3. Compare os resultados de um kernel de 3x3 com um de 7x7. a) O que acontece com as bordas da imagem à medida que o kernel aumenta? Mostre exemplos e explique. b) Como o custo computacional se comporta com o aumento da máscara?
* a) Bordas e nitidez: À medida que o kernel aumenta de 3x3 para 7x7, a área de vizinhança englobada pelo cálculo é maior, gerando um efeito de borramento mais agressivo. O contraste natural das bordas dos objetos é perdido, pois pixels distantes passam a interferir na transição de cor.
* b) Custo computacional: O tempo de processamento cresce drasticamente. Um kernel maior exige iterar sobre mais pixels vizinhos (49 iterações no 7x7 contra 9 no 3x3) para calcular o valor de apenas um único pixel de saída, encarecendo a execução dos laços aninhados.

### 4. No Filtro Gaussiano, qual o impacto visual de aumentar o valor de sigma mantendo o mesmo tamanho de máscara? Como isso se diferencia da média simples?
* Aumentar o sigma (desvio padrão) aumenta a largura da função Gaussiana, o que resulta em um maior grau de suavização e desfoque na imagem. 
* A diferença para a média simples é que, mesmo com o alargamento gerado por um sigma alto, os pesos ainda seguem um formato de sino decrescente a partir do centro. A média, por outro lado, distribui os pesos uniformemente por toda a janela.

### 5. Ao utilizar o Filtro da Média com Limiar, qual foi a principal diferença observada em áreas de "textura suave" versus áreas de "alto contraste"? O limiar cumpriu o papel de preservar a nitidez?
* Em áreas de textura suave (como o céu), a diferença entre a média calculada e o pixel original não ultrapassa o limiar T, então o filtro substitui o valor e efetua a suavização normalmente. 
* Nas áreas de alto contraste (bordas), a diferença excede o limiar T, fazendo com que o algoritmo descarte o cálculo e mantenha o tom de cinza original. 
* Sim, o limiar cumpriu seu papel de preservar a nitidez da imagem ao evitar que as bordas dos objetos fossem diluídas no processo de suavização.

### 6. Explique a lógica de selecionar apenas os k pixels mais próximos em amplitude. Como essa seletividade ajuda a evitar o borramento excessivo?
* A lógica consiste em substituir o pixel central pela média de apenas um subgrupo da janela: os k vizinhos cujas intensidades originais são mais parecidas com a dele.
* Isso evita o borramento da média aritmética simples porque exclui ativamente do cálculo os valores que causam saltos na imagem (como ruídos agudos ou linhas de contorno rígidas), impedindo que misturem suas cores com as da superfície adjacente.

### 7/8. Diferenças e artefatos visuais no tratamento de bordas (Zero Padding vs Replicação):
* Zero Padding: Envolve a imagem original com linhas e colunas de valor zero. Isso resulta em um artefato visual indesejado: uma borda escurecida/preta ao redor da imagem filtrada, gerada pela introdução forçada de valores escuros (0) na janela de convolução nas extremidades.
* Replicação: Copia os pixels das linhas e colunas extremas da imagem para fora dela. Isso elimina o artefato escuro, pois a convolução trabalha com intensidades compatíveis e naturais da própria borda, suavizando os cantos da imagem de forma orgânica.

### 9. Filtro da Moda vs Filtro da Mediana no ruído Sal e Pimenta: Qual se saiu melhor e por quê?
* O Filtro da Mediana apresentou um resultado infinitamente superior. 
* O ruído Sal e Pimenta é caracterizado por valores máximos e mínimos de intensidade alternados. A Mediana funciona garantindo que o valor final venha do centro do array ordenado, sempre descartando esses picos extremos.
* O Filtro da Moda, por outro lado, aloca o valor que mais se repete (mais frequente) na vizinhança. Se o kernel cair sobre um aglomerado de ruído, a moda pode acabar selecionando o próprio ruído (preto ou branco) como o valor de saída, falhando na correção da imagem.
