-- Tabelas que o Power BI importa. Chaves numéricas pequenas: texto repetido 1,8 milhão de vezes pesa no modelo.
create or replace table dOperadora as
select row_number() over (order by modalidade, porte)::int as id_operadora, modalidade, porte
from (select distinct modalidade, porte from internacao);

create or replace table dPaciente as
select row_number() over (order by faixa_etaria, sexo)::int as id_paciente, faixa_etaria, sexo,
       coalesce(try_cast(regexp_extract(faixa_etaria, '\d+') as int), 999)
         - case when faixa_etaria ilike 'menos de%' then 1 else 0 end as ordem_faixa
from (select distinct faixa_etaria, sexo from internacao);

create or replace table dMunicipio as
select distinct i.cod_municipio, coalesce(m.municipio, 'Não divulgado') as municipio,
       coalesce(m.regiao, 'Não divulgada') as regiao
from internacao i left join municipio m using (cod_municipio);

create or replace table dDiagnostico as
select distinct i.cid3,
       case when i.cid3 = 'N/I' then 'Não informado' else i.cid3 || ' ' || coalesce(c.descricao, '(fora da CID-10)') end as diagnostico,
       -- nome curto dos capítulos da CID-10: o oficial tem até 100 letras e corta nos gráficos
       case p.numero
            when 1 then 'Infecciosas e parasitárias'
            when 2 then 'Tumores'
            when 3 then 'Sangue e imunidade'
            when 4 then 'Endócrinas e metabólicas'
            when 5 then 'Transtornos mentais'
            when 6 then 'Sistema nervoso'
            when 7 then 'Olho e anexos'
            when 8 then 'Ouvido'
            when 9 then 'Aparelho circulatório'
            when 10 then 'Aparelho respiratório'
            when 11 then 'Aparelho digestivo'
            when 12 then 'Pele e subcutâneo'
            when 13 then 'Ossos, músculos e articulações'
            when 14 then 'Aparelho geniturinário'
            when 15 then 'Gravidez e parto'
            when 16 then 'Período perinatal'
            when 17 then 'Malformações congênitas'
            when 18 then 'Sintomas e exames sem diagnóstico'
            when 19 then 'Lesões e envenenamentos'
            when 20 then 'Causas externas'
            when 21 then 'Contato com serviço de saúde'
            when 22 then 'Códigos especiais'
            else 'Não informado' end as capitulo,
       coalesce(p.numero, 99) as ordem_capitulo
from internacao i
left join cid_categoria c on c.cid3 = i.cid3
left join cid_capitulo p on i.cid3 between p.inicio and p.fim and i.cid3 <> 'N/I';

create or replace table dAtendimento as
select row_number() over (order by cod_regime, cod_tipo, cod_carater)::int as id_atendimento, a.*,
       coalesce(r.termo, 'Não informado') as regime,
       coalesce(t.termo, 'Não informado') as tipo,
       coalesce(c.termo, 'Não informado') as carater
from (select distinct cod_regime, cod_tipo, cod_carater from internacao) a
left join termo r on r.tabela = 'regime' and r.codigo = a.cod_regime
left join termo t on t.tabela = 'tipo_internacao' and t.codigo = a.cod_tipo
left join termo c on c.tabela = 'carater' and c.codigo = a.cod_carater;

create or replace table dMotivoSaida as
select i.cod_motivo, coalesce(t.termo, 'Não informado') as motivo,
       case when i.cod_motivo between 11 and 19 or i.cod_motivo in (61, 62, 63, 64) then 'Alta'
            when i.cod_motivo between 21 and 28 then 'Seguiu internado'
            when i.cod_motivo between 31 and 32 then 'Transferência'
            when i.cod_motivo between 41 and 43 or i.cod_motivo between 65 and 67 then 'Óbito'
            when i.cod_motivo = 51 then 'Encerramento administrativo'
            else 'Não informado' end as grupo_saida
from (select distinct cod_motivo from internacao) i
left join termo t on t.tabela = 'motivo_saida' and t.codigo = i.cod_motivo;

create or replace table dSituacao as
select row_number() over (order by situacao_valor, situacao_permanencia)::int as id_situacao,
       situacao_valor, situacao_permanencia,
       situacao_valor = 'Válido' as valor_valido, situacao_permanencia = 'Válida' as permanencia_valida
from (select distinct situacao_valor, situacao_permanencia from internacao);

create or replace table fInternacao as
select i.mes, i.cod_municipio, i.cid3, o.id_operadora, p.id_paciente, a.id_atendimento, i.cod_motivo, s.id_situacao,
       i.dias, round(e.dias_esperados, 3) as dias_esperados, i.dias_uti::int as dias_uti,
       i.informado, i.pago, i.glosa
from internacao i
left join esperada e using (id_evento)
join dOperadora o using (modalidade, porte)
join dPaciente p using (faixa_etaria, sexo)
join dAtendimento a using (cod_regime, cod_tipo, cod_carater)
join dSituacao s using (situacao_valor, situacao_permanencia)
order by i.mes, o.id_operadora, i.cod_municipio, i.cid3, i.id_evento;
