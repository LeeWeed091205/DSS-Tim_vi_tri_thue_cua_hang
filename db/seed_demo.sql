-- Dữ liệu giả lập (tiền tố SYNTHETIC:) của 6 bảng mặt bằng, dump bằng pg_dump --data-only.
-- Nạp vào CSDL đã có schema (db/schema.sql): xem README-DEMO.md. Không chứa mật khẩu.
--
-- PostgreSQL database dump
--

\restrict heyzdHNSMeY3vpiW8hJPpS8589cyYnxUSBsslw4VU2XYYiBHaVuQA4eQWPz22wb

-- Dumped from database version 16.16
-- Dumped by pg_dump version 16.16

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Data for Name: doi_thu; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.doi_thu (ma_dt, ten_chuoi, loai_hinh, vi_do, kinh_do) FROM stdin;
4426	SYNTHETIC: đối thủ 01-1	Siêu thị mini	\N	\N
4427	SYNTHETIC: đối thủ 01-2	Cửa hàng tiện lợi	\N	\N
4428	SYNTHETIC: đối thủ 01-3	Cửa hàng tiện lợi	\N	\N
4429	SYNTHETIC: đối thủ 01-4	Cửa hàng tiện lợi	\N	\N
4430	SYNTHETIC: đối thủ 01-5	Siêu thị mini	\N	\N
4431	SYNTHETIC: đối thủ 01-6	Siêu thị mini	\N	\N
4432	SYNTHETIC: đối thủ 02-1	Siêu thị mini	\N	\N
4433	SYNTHETIC: đối thủ 02-2	Cửa hàng tiện lợi	\N	\N
4434	SYNTHETIC: đối thủ 03-1	Siêu thị mini	\N	\N
4435	SYNTHETIC: đối thủ 03-2	Siêu thị mini	\N	\N
4436	SYNTHETIC: đối thủ 03-3	Cửa hàng tiện lợi	\N	\N
4437	SYNTHETIC: đối thủ 03-4	Cửa hàng tiện lợi	\N	\N
4438	SYNTHETIC: đối thủ 03-5	Cửa hàng tiện lợi	\N	\N
4439	SYNTHETIC: đối thủ 04-1	Cửa hàng tiện lợi	\N	\N
4440	SYNTHETIC: đối thủ 04-2	Siêu thị mini	\N	\N
4441	SYNTHETIC: đối thủ 04-3	Cửa hàng tiện lợi	\N	\N
4442	SYNTHETIC: đối thủ 05-1	Cửa hàng tiện lợi	\N	\N
4443	SYNTHETIC: đối thủ 05-2	Siêu thị mini	\N	\N
4444	SYNTHETIC: đối thủ 06-1	Siêu thị mini	\N	\N
4445	SYNTHETIC: đối thủ 06-2	Siêu thị mini	\N	\N
4446	SYNTHETIC: đối thủ 06-3	Siêu thị mini	\N	\N
4447	SYNTHETIC: đối thủ 06-4	Cửa hàng tiện lợi	\N	\N
4448	SYNTHETIC: đối thủ 07-1	Siêu thị mini	\N	\N
4449	SYNTHETIC: đối thủ 07-2	Siêu thị mini	\N	\N
4450	SYNTHETIC: đối thủ 08-1	Cửa hàng tiện lợi	\N	\N
4451	SYNTHETIC: đối thủ 08-2	Cửa hàng tiện lợi	\N	\N
4452	SYNTHETIC: đối thủ 08-3	Siêu thị mini	\N	\N
4453	SYNTHETIC: đối thủ 08-4	Cửa hàng tiện lợi	\N	\N
4454	SYNTHETIC: đối thủ 08-5	Siêu thị mini	\N	\N
4455	SYNTHETIC: đối thủ 09-1	Siêu thị mini	\N	\N
4456	SYNTHETIC: đối thủ 09-2	Siêu thị mini	\N	\N
4457	SYNTHETIC: đối thủ 09-3	Cửa hàng tiện lợi	\N	\N
4458	SYNTHETIC: đối thủ 09-4	Siêu thị mini	\N	\N
4459	SYNTHETIC: đối thủ 10-1	Siêu thị mini	\N	\N
4460	SYNTHETIC: đối thủ 10-2	Siêu thị mini	\N	\N
4461	SYNTHETIC: đối thủ 10-3	Cửa hàng tiện lợi	\N	\N
4462	SYNTHETIC: đối thủ 10-4	Cửa hàng tiện lợi	\N	\N
4463	SYNTHETIC: đối thủ 10-5	Siêu thị mini	\N	\N
4464	SYNTHETIC: đối thủ 10-6	Cửa hàng tiện lợi	\N	\N
4465	SYNTHETIC: đối thủ 11-1	Siêu thị mini	\N	\N
4466	SYNTHETIC: đối thủ 11-2	Cửa hàng tiện lợi	\N	\N
4467	SYNTHETIC: đối thủ 11-3	Cửa hàng tiện lợi	\N	\N
4468	SYNTHETIC: đối thủ 11-4	Cửa hàng tiện lợi	\N	\N
4469	SYNTHETIC: đối thủ 11-5	Siêu thị mini	\N	\N
4470	SYNTHETIC: đối thủ 12-1	Cửa hàng tiện lợi	\N	\N
4471	SYNTHETIC: đối thủ 12-2	Siêu thị mini	\N	\N
4472	SYNTHETIC: đối thủ 12-3	Cửa hàng tiện lợi	\N	\N
4473	SYNTHETIC: đối thủ 12-4	Cửa hàng tiện lợi	\N	\N
4474	SYNTHETIC: đối thủ 12-5	Cửa hàng tiện lợi	\N	\N
4475	SYNTHETIC: đối thủ 13-1	Siêu thị mini	\N	\N
4476	SYNTHETIC: đối thủ 13-2	Cửa hàng tiện lợi	\N	\N
4477	SYNTHETIC: đối thủ 13-3	Siêu thị mini	\N	\N
4478	SYNTHETIC: đối thủ 13-4	Cửa hàng tiện lợi	\N	\N
4479	SYNTHETIC: đối thủ 13-5	Cửa hàng tiện lợi	\N	\N
4480	SYNTHETIC: đối thủ 14-1	Cửa hàng tiện lợi	\N	\N
4481	SYNTHETIC: đối thủ 15-1	Cửa hàng tiện lợi	\N	\N
4482	SYNTHETIC: đối thủ 15-2	Cửa hàng tiện lợi	\N	\N
4483	SYNTHETIC: đối thủ 15-3	Cửa hàng tiện lợi	\N	\N
4484	SYNTHETIC: đối thủ 15-4	Siêu thị mini	\N	\N
4485	SYNTHETIC: đối thủ 16-1	Siêu thị mini	\N	\N
4486	SYNTHETIC: đối thủ 16-2	Cửa hàng tiện lợi	\N	\N
\.


--
-- Data for Name: khu_vuc; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.khu_vuc (ma_kv, ten_phuong, quan_huyen, dan_so, dien_tich_km2) FROM stdin;
467	SYNTHETIC: Phường 1	SYNTHETIC: Quận	12120	1.0100
468	SYNTHETIC: Phường 2	SYNTHETIC: Quận	34540	1.5700
469	SYNTHETIC: Phường 3	SYNTHETIC: Quận	40800	1.3600
470	SYNTHETIC: Phường 4	SYNTHETIC: Quận	49600	1.2400
471	SYNTHETIC: Phường 5	SYNTHETIC: Quận	63960	1.2300
\.


--
-- Data for Name: mat_bang; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.mat_bang (ma_mb, ma_kv, ten_mat_bang, dia_chi, vi_do, kinh_do, gia_thue_tr, dien_tich_m2, dien_tich_de_xe_m2, luot_qua_lai_gio, tinh_trang_nha, thoi_han_hd_nam, la_chinh_chu, nguon_url, ngay_thu_thap) FROM stdin;
1334	467	SYNTHETIC: Mặt bằng giả lập 01	SYNTHETIC: địa chỉ giả lập 01	\N	\N	49.10	184.00	15.00	226	BAN_GIAO_NGAY	2.7	f	SYNTHETIC: seed=2026 mat_bang=01 (không phải dữ liệu thật)	2026-11-26
1335	468	SYNTHETIC: Mặt bằng giả lập 02	SYNTHETIC: địa chỉ giả lập 02	\N	\N	30.50	183.00	25.00	63	SUA_CHUA_LON	5.7	t	SYNTHETIC: seed=2026 mat_bang=02 (không phải dữ liệu thật)	2026-11-26
1336	469	SYNTHETIC: Mặt bằng giả lập 03	SYNTHETIC: địa chỉ giả lập 03	\N	\N	26.60	154.00	15.00	355	SUA_CHUA_LON	3.6	f	SYNTHETIC: seed=2026 mat_bang=03 (không phải dữ liệu thật)	2026-11-26
1337	470	SYNTHETIC: Mặt bằng giả lập 04	SYNTHETIC: địa chỉ giả lập 04	\N	\N	25.60	144.00	25.00	180	SON_SUA_CO_BAN	0.7	t	SYNTHETIC: seed=2026 mat_bang=04 (không phải dữ liệu thật)	2026-11-26
1338	471	SYNTHETIC: Mặt bằng giả lập 05	SYNTHETIC: địa chỉ giả lập 05	\N	\N	25.90	147.00	15.00	628	SON_SUA_CO_BAN	1.3	t	SYNTHETIC: seed=2026 mat_bang=05 (không phải dữ liệu thật)	2026-11-26
1339	467	SYNTHETIC: Mặt bằng giả lập 06	SYNTHETIC: địa chỉ giả lập 06	\N	\N	58.20	35.00	3.00	599	XUONG_CAP_NANG	4.0	t	SYNTHETIC: seed=2026 mat_bang=06 (không phải dữ liệu thật)	2026-11-26
1340	468	SYNTHETIC: Mặt bằng giả lập 07	SYNTHETIC: địa chỉ giả lập 07	\N	\N	23.00	91.00	25.00	787	SAN_DUNG	2.0	f	SYNTHETIC: seed=2026 mat_bang=07 (không phải dữ liệu thật)	2026-11-26
1341	469	SYNTHETIC: Mặt bằng giả lập 08	SYNTHETIC: địa chỉ giả lập 08	\N	\N	30.20	114.00	8.00	172	SAN_DUNG	4.5	t	SYNTHETIC: seed=2026 mat_bang=08 (không phải dữ liệu thật)	2026-11-26
1342	470	SYNTHETIC: Mặt bằng giả lập 09	SYNTHETIC: địa chỉ giả lập 09	\N	\N	58.80	125.00	3.00	119	BAN_GIAO_NGAY	4.3	t	SYNTHETIC: seed=2026 mat_bang=09 (không phải dữ liệu thật)	2026-11-26
1343	471	SYNTHETIC: Mặt bằng giả lập 10	SYNTHETIC: địa chỉ giả lập 10	\N	\N	16.90	50.00	15.00	715	XUONG_CAP_NANG	7.1	f	SYNTHETIC: seed=2026 mat_bang=10 (không phải dữ liệu thật)	2026-11-26
1344	467	SYNTHETIC: Mặt bằng giả lập 11	SYNTHETIC: địa chỉ giả lập 11	\N	\N	28.80	119.00	25.00	575	XUONG_CAP_NANG	1.1	f	SYNTHETIC: seed=2026 mat_bang=11 (không phải dữ liệu thật)	2026-11-26
1345	468	SYNTHETIC: Mặt bằng giả lập 12	SYNTHETIC: địa chỉ giả lập 12	\N	\N	32.30	79.00	15.00	354	SON_SUA_CO_BAN	5.4	t	SYNTHETIC: seed=2026 mat_bang=12 (không phải dữ liệu thật)	2026-11-26
1346	469	SYNTHETIC: Mặt bằng giả lập 13	SYNTHETIC: địa chỉ giả lập 13	\N	\N	16.00	159.00	25.00	99	SUA_CHUA_LON	5.0	t	SYNTHETIC: seed=2026 mat_bang=13 (không phải dữ liệu thật)	2026-11-26
1347	470	SYNTHETIC: Mặt bằng giả lập 14	SYNTHETIC: địa chỉ giả lập 14	\N	\N	9.30	159.00	15.00	927	SON_SUA_CO_BAN	1.1	f	SYNTHETIC: seed=2026 mat_bang=14 (không phải dữ liệu thật)	2026-11-26
1348	471	SYNTHETIC: Mặt bằng giả lập 15	SYNTHETIC: địa chỉ giả lập 15	\N	\N	56.50	51.00	0.00	356	XUONG_CAP_NANG	6.4	t	SYNTHETIC: seed=2026 mat_bang=15 (không phải dữ liệu thật)	2026-11-26
1349	467	SYNTHETIC: Mặt bằng giả lập 16	SYNTHETIC: địa chỉ giả lập 16	\N	\N	13.00	173.00	8.00	595	BAN_GIAO_NGAY	4.4	t	SYNTHETIC: seed=2026 mat_bang=16 (không phải dữ liệu thật)	2026-11-26
\.


--
-- Data for Name: mat_bang_doi_thu; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.mat_bang_doi_thu (ma_mb, ma_dt, khoang_cach_m) FROM stdin;
1334	4426	279.0
1334	4427	492.0
1334	4428	411.0
1334	4429	51.0
1334	4430	425.0
1334	4431	208.0
1335	4432	539.0
1335	4433	202.0
1336	4434	296.0
1336	4435	618.0
1336	4436	459.0
1336	4437	51.0
1336	4438	560.0
1337	4439	798.0
1337	4440	314.0
1337	4441	310.0
1338	4442	356.0
1338	4443	270.0
1339	4444	184.0
1339	4445	738.0
1339	4446	657.0
1339	4447	658.0
1340	4448	222.0
1340	4449	796.0
1341	4450	784.0
1341	4451	530.0
1341	4452	357.0
1341	4453	294.0
1341	4454	355.0
1342	4455	507.0
1342	4456	80.0
1342	4457	900.0
1342	4458	674.0
1343	4459	682.0
1343	4460	137.0
1343	4461	149.0
1343	4462	649.0
1343	4463	679.0
1343	4464	48.0
1344	4465	808.0
1344	4466	742.0
1344	4467	798.0
1344	4468	383.0
1344	4469	652.0
1345	4470	222.0
1345	4471	362.0
1345	4472	758.0
1345	4473	458.0
1345	4474	164.0
1346	4475	258.0
1346	4476	380.0
1346	4477	87.0
1346	4478	610.0
1346	4479	659.0
1347	4480	567.0
1348	4481	290.0
1348	4482	207.0
1348	4483	229.0
1348	4484	564.0
1349	4485	44.0
1349	4486	387.0
\.


--
-- Data for Name: tien_ich; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.tien_ich (ma_ti, ten_ti, loai_ti, quy_mo, vi_do, kinh_do) FROM stdin;
5293	SYNTHETIC: tiện ích 01-1	TRUONG_HOC	lớn	\N	\N
5294	SYNTHETIC: tiện ích 01-2	KHU_DAN_CU	vừa	\N	\N
5295	SYNTHETIC: tiện ích 01-3	VAN_PHONG	vừa	\N	\N
5296	SYNTHETIC: tiện ích 02-1	CHUNG_CU	lớn	\N	\N
5297	SYNTHETIC: tiện ích 02-2	KHU_DAN_CU	vừa	\N	\N
5298	SYNTHETIC: tiện ích 02-3	CHUNG_CU	lớn	\N	\N
5299	SYNTHETIC: tiện ích 02-4	KHU_DAN_CU	nhỏ	\N	\N
5300	SYNTHETIC: tiện ích 02-5	TRUONG_HOC	nhỏ	\N	\N
5301	SYNTHETIC: tiện ích 02-6	TRUONG_HOC	lớn	\N	\N
5302	SYNTHETIC: tiện ích 03-1	CHUNG_CU	vừa	\N	\N
5303	SYNTHETIC: tiện ích 03-2	KHU_DAN_CU	lớn	\N	\N
5304	SYNTHETIC: tiện ích 03-3	KHU_DAN_CU	vừa	\N	\N
5305	SYNTHETIC: tiện ích 03-4	TRUONG_HOC	nhỏ	\N	\N
5306	SYNTHETIC: tiện ích 03-5	CHUNG_CU	vừa	\N	\N
5307	SYNTHETIC: tiện ích 03-6	TRUONG_HOC	nhỏ	\N	\N
5308	SYNTHETIC: tiện ích 03-7	VAN_PHONG	lớn	\N	\N
5309	SYNTHETIC: tiện ích 03-8	KHU_DAN_CU	nhỏ	\N	\N
5310	SYNTHETIC: tiện ích 04-1	CHUNG_CU	lớn	\N	\N
5311	SYNTHETIC: tiện ích 04-2	VAN_PHONG	lớn	\N	\N
5312	SYNTHETIC: tiện ích 04-3	CHUNG_CU	nhỏ	\N	\N
5313	SYNTHETIC: tiện ích 04-4	VAN_PHONG	lớn	\N	\N
5314	SYNTHETIC: tiện ích 05-1	CHUNG_CU	nhỏ	\N	\N
5315	SYNTHETIC: tiện ích 05-2	KHU_DAN_CU	nhỏ	\N	\N
5316	SYNTHETIC: tiện ích 05-3	CHUNG_CU	lớn	\N	\N
5317	SYNTHETIC: tiện ích 05-4	VAN_PHONG	nhỏ	\N	\N
5318	SYNTHETIC: tiện ích 05-5	CHUNG_CU	nhỏ	\N	\N
5319	SYNTHETIC: tiện ích 06-1	CHUNG_CU	vừa	\N	\N
5320	SYNTHETIC: tiện ích 06-2	VAN_PHONG	nhỏ	\N	\N
5321	SYNTHETIC: tiện ích 06-3	CHUNG_CU	vừa	\N	\N
5322	SYNTHETIC: tiện ích 06-4	VAN_PHONG	vừa	\N	\N
5323	SYNTHETIC: tiện ích 06-5	TRUONG_HOC	lớn	\N	\N
5324	SYNTHETIC: tiện ích 07-1	KHU_DAN_CU	lớn	\N	\N
5325	SYNTHETIC: tiện ích 07-2	CHUNG_CU	vừa	\N	\N
5326	SYNTHETIC: tiện ích 07-3	TRUONG_HOC	vừa	\N	\N
5327	SYNTHETIC: tiện ích 08-1	VAN_PHONG	nhỏ	\N	\N
5328	SYNTHETIC: tiện ích 08-2	TRUONG_HOC	lớn	\N	\N
5329	SYNTHETIC: tiện ích 08-3	CHUNG_CU	vừa	\N	\N
5330	SYNTHETIC: tiện ích 08-4	KHU_DAN_CU	nhỏ	\N	\N
5331	SYNTHETIC: tiện ích 08-5	CHUNG_CU	nhỏ	\N	\N
5332	SYNTHETIC: tiện ích 08-6	VAN_PHONG	nhỏ	\N	\N
5333	SYNTHETIC: tiện ích 09-1	VAN_PHONG	nhỏ	\N	\N
5334	SYNTHETIC: tiện ích 09-2	KHU_DAN_CU	vừa	\N	\N
5335	SYNTHETIC: tiện ích 10-1	TRUONG_HOC	lớn	\N	\N
5336	SYNTHETIC: tiện ích 10-2	TRUONG_HOC	vừa	\N	\N
5337	SYNTHETIC: tiện ích 10-3	CHUNG_CU	lớn	\N	\N
5338	SYNTHETIC: tiện ích 10-4	VAN_PHONG	vừa	\N	\N
5339	SYNTHETIC: tiện ích 11-1	VAN_PHONG	nhỏ	\N	\N
5340	SYNTHETIC: tiện ích 11-2	VAN_PHONG	lớn	\N	\N
5341	SYNTHETIC: tiện ích 11-3	VAN_PHONG	vừa	\N	\N
5342	SYNTHETIC: tiện ích 11-4	CHUNG_CU	vừa	\N	\N
5343	SYNTHETIC: tiện ích 11-5	KHU_DAN_CU	lớn	\N	\N
5344	SYNTHETIC: tiện ích 11-6	VAN_PHONG	vừa	\N	\N
5345	SYNTHETIC: tiện ích 11-7	TRUONG_HOC	nhỏ	\N	\N
5346	SYNTHETIC: tiện ích 12-1	KHU_DAN_CU	nhỏ	\N	\N
5347	SYNTHETIC: tiện ích 12-2	VAN_PHONG	nhỏ	\N	\N
5348	SYNTHETIC: tiện ích 12-3	CHUNG_CU	vừa	\N	\N
5349	SYNTHETIC: tiện ích 12-4	TRUONG_HOC	nhỏ	\N	\N
5350	SYNTHETIC: tiện ích 13-1	TRUONG_HOC	vừa	\N	\N
5351	SYNTHETIC: tiện ích 13-2	KHU_DAN_CU	vừa	\N	\N
5352	SYNTHETIC: tiện ích 14-1	TRUONG_HOC	lớn	\N	\N
5353	SYNTHETIC: tiện ích 14-2	CHUNG_CU	nhỏ	\N	\N
5354	SYNTHETIC: tiện ích 14-3	KHU_DAN_CU	lớn	\N	\N
5355	SYNTHETIC: tiện ích 15-1	TRUONG_HOC	vừa	\N	\N
5356	SYNTHETIC: tiện ích 15-2	TRUONG_HOC	nhỏ	\N	\N
5357	SYNTHETIC: tiện ích 15-3	KHU_DAN_CU	lớn	\N	\N
5358	SYNTHETIC: tiện ích 16-1	TRUONG_HOC	vừa	\N	\N
5359	SYNTHETIC: tiện ích 16-2	KHU_DAN_CU	nhỏ	\N	\N
5360	SYNTHETIC: tiện ích 16-3	TRUONG_HOC	lớn	\N	\N
5361	SYNTHETIC: tiện ích 16-4	TRUONG_HOC	nhỏ	\N	\N
5362	SYNTHETIC: tiện ích 16-5	KHU_DAN_CU	nhỏ	\N	\N
5363	SYNTHETIC: tiện ích 16-6	TRUONG_HOC	nhỏ	\N	\N
5364	SYNTHETIC: tiện ích 16-7	CHUNG_CU	vừa	\N	\N
\.


--
-- Data for Name: mat_bang_tien_ich; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.mat_bang_tien_ich (ma_mb, ma_ti, khoang_cach_di_bo_m) FROM stdin;
1334	5293	726.0
1334	5294	337.0
1334	5295	525.0
1335	5296	536.0
1335	5297	42.0
1335	5298	487.0
1335	5299	470.0
1335	5300	818.0
1335	5301	91.0
1336	5302	510.0
1336	5303	241.0
1336	5304	740.0
1336	5305	569.0
1336	5306	699.0
1336	5307	562.0
1336	5308	580.0
1336	5309	604.0
1337	5310	641.0
1337	5311	805.0
1337	5312	599.0
1337	5313	764.0
1338	5314	404.0
1338	5315	692.0
1338	5316	417.0
1338	5317	712.0
1338	5318	77.0
1339	5319	317.0
1339	5320	513.0
1339	5321	536.0
1339	5322	469.0
1339	5323	193.0
1340	5324	282.0
1340	5325	830.0
1340	5326	193.0
1341	5327	106.0
1341	5328	242.0
1341	5329	180.0
1341	5330	828.0
1341	5331	676.0
1341	5332	843.0
1342	5333	325.0
1342	5334	690.0
1343	5335	83.0
1343	5336	764.0
1343	5337	801.0
1343	5338	206.0
1344	5339	677.0
1344	5340	495.0
1344	5341	178.0
1344	5342	169.0
1344	5343	106.0
1344	5344	61.0
1344	5345	292.0
1345	5346	447.0
1345	5347	413.0
1345	5348	254.0
1345	5349	555.0
1346	5350	820.0
1346	5351	379.0
1347	5352	841.0
1347	5353	558.0
1347	5354	112.0
1348	5355	325.0
1348	5356	810.0
1348	5357	231.0
1349	5358	238.0
1349	5359	193.0
1349	5360	105.0
1349	5361	51.0
1349	5362	761.0
1349	5363	554.0
1349	5364	691.0
\.


--
-- Name: doi_thu_ma_dt_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.doi_thu_ma_dt_seq', 4486, true);


--
-- Name: khu_vuc_ma_kv_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.khu_vuc_ma_kv_seq', 471, true);


--
-- Name: mat_bang_ma_mb_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.mat_bang_ma_mb_seq', 1349, true);


--
-- Name: tien_ich_ma_ti_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.tien_ich_ma_ti_seq', 5364, true);


--
-- PostgreSQL database dump complete
--

\unrestrict heyzdHNSMeY3vpiW8hJPpS8589cyYnxUSBsslw4VU2XYYiBHaVuQA4eQWPz22wb

