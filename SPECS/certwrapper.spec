%global package_speccommit e48c702f53ee15249e05a168c6fa51f45b0e27a6
%global usver 20240117
%global xsver 7
%global xsrel %{xsver}%{?xscount}%{?xshash}
%global package_srccommit c443a5fa7210f2dcd12e2b0825e70fda16592d4e

# Disable debuginfo package since RPM cannot extract debuginfo from
# the PE binary.
%global debug_package %{nil}

Name: certwrapper
Version: 20240117
Release: %{?xsrel}.0.SB.1%{?dist}
Summary: Contains certificates for Secure Boot
License: BSD-2-Clause-Patent

URL: https://github.com/rhboot/certwrapper
Source0: certwrapper-20240117.tar.gz
# Public sb-test certificate (DER), trusted for grub, xen and the kernel
Source1: sb-test.cer
Patch0: set-sbat-data.patch
Patch1: revocations.patch
Patch2: set-nx_compat.patch

BuildRequires: gcc
BuildRequires: nss-tools
BuildRequires: efitools
BuildRequires: gnu-efi-devel
BuildRequires: openssl

%description
This package contains certificates for Secure Boot, packaged in an EFI
binary. The certificates are used by Shim.

%prep
%autosetup -p1

%build
openssl x509 -inform der -in %{SOURCE1} -outform pem -out sb-test.crt
cert-to-efi-sig-list sb-test.crt db.esl

sed -i -e 's/@@VERSION@@/%{version}/g' -e 's/@@RELEASE@@/%{release}/g' data/sbat.csv

if [[ -f /etc/pki/xs-secureboot-dev-certs/revocations.csv ]]
then
  cp -f /etc/pki/xs-secureboot-dev-certs/revocations.csv data/revocations.csv
else
  > data/revocations.csv
fi

make CFLAGS="-I/usr/include/efi"

# The EFI binaries are left unsigned: signing is done separately.

%install
mkdir -p %{buildroot}/boot/efi/EFI/xenserver
install -m 755 certwrapper.efi %{buildroot}/boot/efi/EFI/xenserver/shim_certificate_0.efi
install -m 755 revocations.efi %{buildroot}/boot/efi/EFI/xenserver/revocations.efi

%files
/boot/efi/EFI/xenserver/*

%changelog
* Thu Dec 03 2026 Corentin Oparowski <corentin.oparowski@vates.tech> - 20240117-8
- Trust the sb-test certificate (db) instead of the XS9 certificates
- Build unsigned EFI binaries: signing is done separately

* Wed Oct 08 2025 Ross Lagerwall <ross.lagerwall@citrix.com> - 20240117-7
- CP-47917: Re-sign with new key

* Thu Aug 21 2025 Ross Lagerwall <ross.lagerwall@citrix.com> - 20240117-6
- CP-308091: Set NX_COMPAT flag

* Fri Jul 04 2025 Ross Lagerwall <ross.lagerwall@citrix.com> - 20240117-5
- Update SBAT email address

* Wed May 21 2025 Ross Lagerwall <ross.lagerwall@citrix.com> - 20240117-4
- Simplify signing build dependencies to just xssign-macros

* Thu Apr 17 2025 Ross Lagerwall <ross.lagerwall@citrix.com> - 20240117-3
- CP-49469: Depend on python3-xssign

* Mon Mar 17 2025 Ross Lagerwall <ross.lagerwall@citrix.com> - 20240117-2
- CP-53944: Make compatible with shim 16

* Mon Mar 11 2024 Ross Lagerwall <ross.lagerwall@citrix.com> - 20240117-1
- Initial packaging
