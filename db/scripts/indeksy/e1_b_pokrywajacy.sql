CREATE INDEX ix_pz_lek_data_pokr ON PozycjaZamowienia (LekID, DataDostarczenia, ID, CenaZakupu, ZamowienieID);

CREATE INDEX ix_ps_lek_sprz_ilosc ON PozycjaSprzedazy (LekID, SprzedazID, Ilosc);

CREATE INDEX ix_pz_nr_kodu ON PozycjaZamowienia (TO_NUMBER(SUBSTR(KodPozycji, 3)));
