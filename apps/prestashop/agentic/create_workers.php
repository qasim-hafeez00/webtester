<?php
// Worker accounts for parallel exploration (D52; written by us, not part of the benchmark):
// sellerNN@prestashop.test (back-office employee, SuperAdmin profile, as the benchmark's admin) and
// buyerNN@prestashop.test (shop customer, as the benchmark's auto.customer), NN = 01..16, password below.
require '/var/www/html/config/config.inc.php';

const PW = 'Worker-pw-2026';
$lang = (int) Configuration::get('PS_LANG_DEFAULT');
for ($i = 1; $i <= 16; $i++) {
    $nn = sprintf('%02d', $i);
    $mail = "seller$nn@prestashop.test";
    if (!Employee::employeeExists($mail)) {
        $e = new Employee();
        $e->firstname = 'Seller';
        $e->lastname = "Worker" . chr(64 + $i);  // names may not contain digits
        $e->email = $mail;
        $e->passwd = password_hash(PW, PASSWORD_BCRYPT);
        $e->id_profile = 1;
        $e->id_lang = $lang;
        $e->active = 1;
        $e->default_tab = (int) Tab::getIdFromClassName('AdminDashboard');
        $e->add();
    }
    $mail = "buyer$nn@prestashop.test";
    if (!Customer::getCustomersByEmail($mail)) {
        $c = new Customer();
        $c->firstname = 'Buyer';
        $c->lastname = "Worker" . chr(64 + $i);
        $c->email = $mail;
        $c->passwd = password_hash(PW, PASSWORD_BCRYPT);
        $c->active = 1;
        $c->add();
    }
}
echo "16 sellers, 16 buyers\n";
