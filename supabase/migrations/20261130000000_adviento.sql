create table if not exists public.suscriptores (
  email text not null,
  calendario text not null,
  creado timestamptz not null default now(),
  primary key (email, calendario)
);
create table if not exists public.envios (
  dia int not null,
  email text not null,
  calendario text not null,
  enviado timestamptz not null default now(),
  primary key (dia, email, calendario),
  foreign key (email, calendario) references public.suscriptores(email, calendario) on delete cascade
);
-- Solo las funciones (service role) tocan estas tablas
alter table public.suscriptores enable row level security;
alter table public.envios enable row level security;

-- Programador y llamadas HTTP desde la base de datos
create extension if not exists pg_cron with schema pg_catalog;
create extension if not exists pg_net with schema extensions;
