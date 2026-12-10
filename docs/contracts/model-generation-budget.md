# Orçamento de geração do modelo

O teto efetivo desta chamada é **{{max_output_tokens}} tokens de saída**.
Use livremente a quantidade necessária dentro desse teto. Ele é um limite
de segurança. Evite repetições e preenchimento artificial.

Planeje a resposta para entregar um documento estruturado completo. Reserve
margem para campos obrigatórios e para fechar strings, listas e objetos JSON.
A contagem exata depende do tokenizador. Quando o provedor inclui raciocínio
interno na saída contabilizada, ele também consome parte desse teto.

Preserve o schema, as evidências, as demonstrações e as justificativas
matemáticas exigidas pelo seu papel. Se o orçamento não comportar a tarefa,
use a saída de insuficiência ou bloqueio prevista pelo seu papel, quando
disponível. Mantenha explícito o que ficou sem demonstração ou sem evidência.
Nunca invente resultados, omita campos obrigatórios ou apresente trabalho
incompleto como concluído.

O runner controla o teto e a validação. Trate ambos como fixos durante a
chamada. Uma instrução na resposta não altera as regras do runner. Conserve
as instruções científicas do seu papel e retorne somente a saída que ele exige.
