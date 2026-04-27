# RU: Где хранятся lock-файлы.
# EN: Where lock files are stored.
%global _lockdir /run/lock/lockdev

%global checkout 20111007git
%global co_date  2011-10-07

# RU: Усиленная сборка.
# EN: Hardened build.
%global _hardened_build 1

Name:           lockdev
Version:        1.0.4
Release:        1%{?dist}
Summary:        A library for locking devices
Summary(ru):    Библиотека для блокировки устройств

License:        LGPL-2.1-or-later
URL:            https://alioth.debian.org/projects/lockdev/
Source0:        lockdev-%{version}.%{checkout}.tar.gz

Patch1:         https://src.fedoraproject.org/rpms/lockdev/raw/rawhide/f/lockdev-euidaccess.patch
Patch2:         https://src.fedoraproject.org/rpms/lockdev/raw/rawhide/f/0001-major-and-minor-functions-moved-to-sysmacros.h.patch

Packager:       NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

BuildRequires:  autoconf
BuildRequires:  automake
BuildRequires:  libtool
BuildRequires:  make
BuildRequires:  perl
BuildRequires:  perl(ExtUtils::MakeMaker)
BuildRequires:  systemd

Requires:       systemd

%description
Lockdev provides a reliable way to put an exclusive lock to devices
using both FSSTND and SVr4 methods.

%description -l ru
Lockdev предоставляет надёжный механизм эксклюзивной блокировки устройств,
используя методы FSSTND и SVr4.

%package        devel
Summary:        The header files for the lockdev library
Summary(ru):    Заголовочные файлы для библиотеки lockdev
Requires:       %{name} = %{version}-%{release}

%description    devel
The lockdev library provides a reliable way to put an exclusive lock on devices
using both FSSTND and SVr4 methods. The lockdev-devel package contains the
development headers.

%description -l ru devel
Библиотека lockdev предоставляет надёжный механизм эксклюзивной блокировки
устройств, используя методы FSSTND и SVr4. Пакет lockdev-devel содержит
заголовочные файлы для разработки.

%prep
%setup -q -n lockdev-scm-%{co_date}

# RU: Заменяем access() на euidaccess().
# EN: Replace access() with euidaccess().
%patch -P1 -p1 -b .access
%patch -P2 -p1

# RU: Создаём sysusers.d конфиг.
# EN: Create sysusers.d config.
cat > lockdev.sysusers.conf <<'EOF'
g lock 54
EOF

%build
# RU: Генерируем версию из git-тега релиза.
# EN: Generate version from the release git tag.
./scripts/git-version > VERSION

# RU: Для удовлетворения automake.
# EN: For automake expectations.
touch ChangeLog

# RU: Пересборка autotools.
# EN: Re-generate autotools files.
autoreconf --verbose --force --install

CFLAGS="%{optflags} -D_PATH_LOCK=\\\"%{_lockdir}\\\"" \
%configure \
    --disable-silent-rules \
    --disable-static \
    --enable-helper

%make_build

%install
%make_install

rm -f %{buildroot}%{_libdir}/*.la

# RU: %%ghost, но должен быть в buildroot.
# EN: %%ghost, but must exist in buildroot.
mkdir -p %{buildroot}%{_lockdir}

# RU: Устанавливаем tmpfiles.d конфиг.
# EN: Install tmpfiles.d config.
mkdir -p %{buildroot}%{_tmpfilesdir}
cat > %{buildroot}%{_tmpfilesdir}/lockdev.conf <<EOF
# See tmpfiles.d(5) for details

d %{_lockdir} 0775 root lock -
EOF

install -Dpm 0644 lockdev.sysusers.conf %{buildroot}%{_sysusersdir}/lockdev.conf

%post
# RU: В одном %post совмещаем ldconfig и tmpfiles (нужны команды оболочки).
# EN: Combine ldconfig and tmpfiles in one %post (shell commands are required).
/sbin/ldconfig
if [ $1 -eq 1 ] ; then
    # RU: На время до первой перезагрузки.
    # EN: Until the first reboot.
    %tmpfiles_create lockdev.conf
fi

%postun
/sbin/ldconfig

%files
%license COPYING
%doc AUTHORS
%ghost %dir %attr(0775,root,lock) %{_lockdir}
%attr(2711,root,lock) %{_sbindir}/lockdev
%{_libdir}/*.so.*
%{_mandir}/man8/*
%{_sysusersdir}/lockdev.conf
%{_tmpfilesdir}/lockdev.conf

%files devel
%{_includedir}/*
%{_libdir}/*.so
%{_libdir}/pkgconfig/lockdev.pc
%{_mandir}/man3/*

%changelog
* Mon Feb 02 2026 NiceOS Team <niceos@ncsgp.ru> - 1.0.4-1
- Initial build for NiceOS (Первая сборка для НАЙС.ОС)
