--
-- PostgreSQL database dump
--

\restrict iHgwbEylL0VQuu7KlO07RkTYb4svhE9XjtLbPRXM3dgcte16M9nPc4fzyEoZTVe

-- Dumped from database version 17.7 (Debian 17.7-3.pgdg12+1)
-- Dumped by pg_dump version 18.3 (Ubuntu 18.3-1.pgdg24.04+1)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Name: public; Type: SCHEMA; Schema: -; Owner: postgres
--

-- *not* creating schema, since initdb creates it


ALTER SCHEMA public OWNER TO postgres;

--
-- Name: MachineStatus; Type: TYPE; Schema: public; Owner: postgres
--

CREATE TYPE public."MachineStatus" AS ENUM (
    'online',
    'offline',
    'maintenance'
);


ALTER TYPE public."MachineStatus" OWNER TO postgres;

--
-- Name: cardstatus; Type: TYPE; Schema: public; Owner: postgres
--

CREATE TYPE public.cardstatus AS ENUM (
    'active',
    'passive'
);


ALTER TYPE public.cardstatus OWNER TO postgres;

--
-- Name: machinestatus; Type: TYPE; Schema: public; Owner: postgres
--

CREATE TYPE public.machinestatus AS ENUM (
    'online',
    'offline',
    'busy',
    'a'
);


ALTER TYPE public.machinestatus OWNER TO postgres;

--
-- Name: set_expiry_data(); Type: FUNCTION; Schema: public; Owner: postgres
--

CREATE FUNCTION public.set_expiry_data() RETURNS trigger
    LANGUAGE plpgsql
    AS $$
BEGIN
    -- expiry_data is set to one year after issue_data
    NEW.expiry_data := COALESCE(NEW.issue_data, NOW()) + INTERVAL '1 year';
    RETURN NEW;
END;
$$;


ALTER FUNCTION public.set_expiry_data() OWNER TO postgres;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: arcades; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.arcades (
    id character varying NOT NULL,
    name character varying NOT NULL,
    location character varying
);


ALTER TABLE public.arcades OWNER TO postgres;

--
-- Name: cards; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.cards (
    card_id character varying NOT NULL,
    owner_name character varying,
    contact_no character varying(10),
    balance double precision,
    arcade_id character varying,
    issue_data timestamp without time zone DEFAULT now() NOT NULL,
    expiry_data timestamp without time zone NOT NULL
);


ALTER TABLE public.cards OWNER TO postgres;

--
-- Name: machines; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.machines (
    id character varying NOT NULL,
    name character varying NOT NULL,
    cost_per_play double precision,
    arcade_id character varying,
    secret_key character varying NOT NULL,
    status public."MachineStatus" DEFAULT 'online'::public."MachineStatus" NOT NULL
);


ALTER TABLE public.machines OWNER TO postgres;

--
-- Name: punch_history; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.punch_history (
    id integer NOT NULL,
    card_id character varying,
    machine_id character varying,
    arcade_id character varying,
    cost_at_time double precision,
    "timestamp" timestamp with time zone DEFAULT now()
);


ALTER TABLE public.punch_history OWNER TO postgres;

--
-- Name: punch_history_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.punch_history_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.punch_history_id_seq OWNER TO postgres;

--
-- Name: punch_history_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.punch_history_id_seq OWNED BY public.punch_history.id;


--
-- Name: recharge_history; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.recharge_history (
    id integer NOT NULL,
    card_id character varying,
    amount double precision,
    "timestamp" timestamp with time zone DEFAULT now(),
    payment_type character varying NOT NULL
);


ALTER TABLE public.recharge_history OWNER TO postgres;

--
-- Name: recharge_history_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.recharge_history_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.recharge_history_id_seq OWNER TO postgres;

--
-- Name: recharge_history_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.recharge_history_id_seq OWNED BY public.recharge_history.id;


--
-- Name: users; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.users (
    username character varying NOT NULL,
    hashed_password character varying NOT NULL,
    role character varying,
    arcade_id character varying,
    phone_number character varying,
    sms_opt_in boolean,
    id integer NOT NULL
);


ALTER TABLE public.users OWNER TO postgres;

--
-- Name: users_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.users_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.users_id_seq OWNER TO postgres;

--
-- Name: users_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.users_id_seq OWNED BY public.users.id;


--
-- Name: punch_history id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.punch_history ALTER COLUMN id SET DEFAULT nextval('public.punch_history_id_seq'::regclass);


--
-- Name: recharge_history id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.recharge_history ALTER COLUMN id SET DEFAULT nextval('public.recharge_history_id_seq'::regclass);


--
-- Name: users id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users ALTER COLUMN id SET DEFAULT nextval('public.users_id_seq'::regclass);


--
-- Data for Name: arcades; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.arcades (id, name, location) FROM stdin;
ARC_AKA_<built-in method upper of str object at 0x77d0347723f0>	akash	delhi
ARC_DYN_<built-in method upper of str object at 0x79aad97f50b0>	Dynamic Amusement	Faridabad
ARC_AKA_DI	Akash	dilshad garden 
\.


--
-- Data for Name: cards; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.cards (card_id, owner_name, contact_no, balance, arcade_id, issue_data, expiry_data) FROM stdin;
stringst	string	stringstri	1	\N	2026-03-15 15:39:37.340246	2027-03-15 15:39:37.340246
stringsy	string	stringstri	1	\N	2026-03-15 15:47:43.826952	2027-03-15 15:47:43.826952
strings3	string	stringstri	0	\N	2026-03-15 15:49:41.217871	2027-03-15 15:49:41.217871
73390F05	mansimaran	9999999999	100000	\N	2026-03-21 05:28:44.695265	2027-03-21 05:28:44.695265
\.


--
-- Data for Name: machines; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.machines (id, name, cost_per_play, arcade_id, secret_key, status) FROM stdin;
string	string	0	\N	1b430a71a2ebf59ffe3cd98df696b26a2f50465b33f49e7a02e8a174aa3e5b95	online
2	a	111	ARC_AKA_DI	d2eede9ce088655e87307e0181cdf83bd78d0aaba4703844584d6d12eefd7386	online
\.


--
-- Data for Name: punch_history; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.punch_history (id, card_id, machine_id, arcade_id, cost_at_time, "timestamp") FROM stdin;
1	73390F05	string	\N	0	2026-03-21 05:51:58.27907+00
\.


--
-- Data for Name: recharge_history; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.recharge_history (id, card_id, amount, "timestamp", payment_type) FROM stdin;
1	strings3	101	2026-03-15 15:55:32.301543+00	Cash
2	strings3	-102	2026-03-15 15:56:15.832589+00	Cash
\.


--
-- Data for Name: users; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.users (username, hashed_password, role, arcade_id, phone_number, sms_opt_in, id) FROM stdin;
admin	$2b$12$V5Fh3uPlhIKIU3YC3XYiEeVnHGZFbaQuKTDL48eebmY7zU.vnjQq2	administrator	\N	\N	t	1
Akash	$2b$12$CKgOgx.XYk2IkWPvGHpvheff0EkIrFjQ20YfPN01zj2Ryc4fCQZ4S	manager	ARC_AKA_DI	\N	t	2
Megha	$2b$12$/MbbW7nPmRjeNN0.9Hcw9er96eUxcjJavgd4P2Au6uVi1WUmHO9tm	manager	ARC_AKA_DI	\N	t	3
Megha	$2b$12$SnCdqDITa0XyKXG9XdRDZ.IQETG.mxC8CRljo9uOrYEjlmovsItI2	manager	ARC_AKA_DI	+42128880437	t	4
Megha	$2b$12$bgFxgbCjA/Ofl.u9oyDfAeLdiGpTGzrSBfTVXnVQJNgZOegK3LNES	manager	ARC_AKA_DI	+42128880437	t	5
Megha	$2b$12$VYI6QHr4WhLWWjgndJZy2.RjypT4w3ezcdzUvufUr3ewQ5FofZQSi	manager	ARC_AKA_DI	+42128880437	t	6
Yash	$2b$12$JkFO4qPZ1gQGOSpfDCPf8O.GQiT8iO/scINxczKMetspJffKNHqd2	manager	ARC_AKA_DI	604024588647930	t	7
\.


--
-- Name: punch_history_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.punch_history_id_seq', 1, true);


--
-- Name: recharge_history_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.recharge_history_id_seq', 2, true);


--
-- Name: users_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.users_id_seq', 7, true);


--
-- Name: arcades arcades_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.arcades
    ADD CONSTRAINT arcades_pkey PRIMARY KEY (id);


--
-- Name: cards cards_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.cards
    ADD CONSTRAINT cards_pkey PRIMARY KEY (card_id);


--
-- Name: machines machines_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.machines
    ADD CONSTRAINT machines_pkey PRIMARY KEY (id);


--
-- Name: punch_history punch_history_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.punch_history
    ADD CONSTRAINT punch_history_pkey PRIMARY KEY (id);


--
-- Name: recharge_history recharge_history_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.recharge_history
    ADD CONSTRAINT recharge_history_pkey PRIMARY KEY (id);


--
-- Name: users users_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_pkey PRIMARY KEY (id);


--
-- Name: ix_arcades_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_arcades_id ON public.arcades USING btree (id);


--
-- Name: ix_cards_card_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_cards_card_id ON public.cards USING btree (card_id);


--
-- Name: ix_machines_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_machines_id ON public.machines USING btree (id);


--
-- Name: ix_punch_history_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_punch_history_id ON public.punch_history USING btree (id);


--
-- Name: ix_recharge_history_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_recharge_history_id ON public.recharge_history USING btree (id);


--
-- Name: ix_users_username; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_users_username ON public.users USING btree (username);


--
-- Name: cards trg_set_expiry_data; Type: TRIGGER; Schema: public; Owner: postgres
--

CREATE TRIGGER trg_set_expiry_data BEFORE INSERT OR UPDATE ON public.cards FOR EACH ROW EXECUTE FUNCTION public.set_expiry_data();


--
-- Name: cards cards_arcade_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.cards
    ADD CONSTRAINT cards_arcade_id_fkey FOREIGN KEY (arcade_id) REFERENCES public.arcades(id);


--
-- Name: machines machines_arcade_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.machines
    ADD CONSTRAINT machines_arcade_id_fkey FOREIGN KEY (arcade_id) REFERENCES public.arcades(id);


--
-- Name: punch_history punch_history_arcade_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.punch_history
    ADD CONSTRAINT punch_history_arcade_id_fkey FOREIGN KEY (arcade_id) REFERENCES public.arcades(id);


--
-- Name: punch_history punch_history_card_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.punch_history
    ADD CONSTRAINT punch_history_card_id_fkey FOREIGN KEY (card_id) REFERENCES public.cards(card_id);


--
-- Name: punch_history punch_history_machine_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.punch_history
    ADD CONSTRAINT punch_history_machine_id_fkey FOREIGN KEY (machine_id) REFERENCES public.machines(id);


--
-- Name: recharge_history recharge_history_card_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.recharge_history
    ADD CONSTRAINT recharge_history_card_id_fkey FOREIGN KEY (card_id) REFERENCES public.cards(card_id);


--
-- Name: users users_arcade_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_arcade_id_fkey FOREIGN KEY (arcade_id) REFERENCES public.arcades(id);


--
-- Name: DEFAULT PRIVILEGES FOR SEQUENCES; Type: DEFAULT ACL; Schema: -; Owner: postgres
--

ALTER DEFAULT PRIVILEGES FOR ROLE postgres GRANT ALL ON SEQUENCES TO postgres;


--
-- Name: DEFAULT PRIVILEGES FOR TYPES; Type: DEFAULT ACL; Schema: -; Owner: postgres
--

ALTER DEFAULT PRIVILEGES FOR ROLE postgres GRANT ALL ON TYPES TO postgres;


--
-- Name: DEFAULT PRIVILEGES FOR FUNCTIONS; Type: DEFAULT ACL; Schema: -; Owner: postgres
--

ALTER DEFAULT PRIVILEGES FOR ROLE postgres GRANT ALL ON FUNCTIONS TO postgres;


--
-- Name: DEFAULT PRIVILEGES FOR TABLES; Type: DEFAULT ACL; Schema: -; Owner: postgres
--

ALTER DEFAULT PRIVILEGES FOR ROLE postgres GRANT ALL ON TABLES TO postgres;


--
-- PostgreSQL database dump complete
--

\unrestrict iHgwbEylL0VQuu7KlO07RkTYb4svhE9XjtLbPRXM3dgcte16M9nPc4fzyEoZTVe

