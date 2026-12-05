-- Los mensajitos que ella escribe en la ranura de la puertita.
create table if not exists public.mensajes (
  id bigint generated always as identity primary key,
  calendario text not null,
  dia int not null,
  texto text not null,
  creado timestamptz not null default now()
);
create index if not exists mensajes_cal_creado on public.mensajes (calendario, creado desc);
-- Solo las funciones (service role) la tocan
alter table public.mensajes enable row level security;
