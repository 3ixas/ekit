update invoices
set discount_pence = round(subtotal_pence * discount_percent / 100)
where discount_pence is null and discount_percent is not null;

update invoices set discount_pence = 0 where discount_pence is null;

alter table invoices alter column discount_pence set not null;
alter table invoices drop column discount_percent;
