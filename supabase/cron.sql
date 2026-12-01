-- Programa el aviso diario: 03:50 UTC = 11:50 PM en República Dominicana,
-- del 2 al 26 de diciembre en UTC = noches del 1 al 25 de diciembre en RD.
select cron.unschedule('recordatorio-adviento')
where exists (select 1 from cron.job where jobname = 'recordatorio-adviento');

select cron.schedule(
  'recordatorio-adviento',
  '50 3 2-26 12 *',
  $$
  select net.http_post(
    url := 'https://msgvzmymquifmyjyaozl.supabase.co/functions/v1/recordatorio',
    headers := '{"Content-Type": "application/json"}'::jsonb,
    body := '{}'::jsonb
  );
  $$
);
