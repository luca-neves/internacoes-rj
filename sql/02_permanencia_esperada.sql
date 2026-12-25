-- Permanência esperada: a média do RJ para pacientes parecidos (diagnóstico, tipo, caráter e idade).
-- Grupo com menos de 30 saídas não sustenta média própria e cai para um grupo mais amplo.
-- Como cada saída pertence a um grupo só, a soma do esperado fecha com a soma do observado no estado.
create or replace table esperada as
with saida as (
    select id_evento, dias, cid3, cod_tipo, cod_carater, faixa_etaria,
        count(*) over (partition by cid3, cod_tipo, cod_carater, faixa_etaria) as n_completo,
        count(*) over (partition by cid3, cod_tipo, cod_carater)               as n_sem_idade
    from internacao
    where situacao_permanencia = 'Válida'
),
grupo as (
    select id_evento, dias,
        case
            when n_completo >= 30  then concat_ws('|', cid3, cod_tipo, cod_carater, faixa_etaria)
            when n_sem_idade >= 30 then concat_ws('|', cid3, cod_tipo, cod_carater, 'todas as idades')
            else concat_ws('|', 'todos os CID', cod_tipo, cod_carater)
        end as grupo
    from saida
)
select id_evento, grupo, avg(dias) over (partition by grupo) as dias_esperados
from grupo;
