# Changelog

## [6.11.0](https://github.com/nmcassa/letterboxdpy/compare/v6.10.0...v6.11.0) (2026-12-26)


### Features

* **movie:** implement get_reviews_by_rating ([#237](https://github.com/nmcassa/letterboxdpy/issues/237)) ([bb47cf2](https://github.com/nmcassa/letterboxdpy/commit/bb47cf23d7b80d5eb7b199a49c8ac8fb72414958))


### Bug Fixes

* **movie:** use tab-panel-details for extended details ([#235](https://github.com/nmcassa/letterboxdpy/issues/235)) ([78f6532](https://github.com/nmcassa/letterboxdpy/commit/78f6532c92d7de9faf048d3c0138f58cc408e12f))

## [6.10.0](https://github.com/nmcassa/letterboxdpy/compare/v6.9.0...v6.10.0) (2026-12-26)


### Features

* **films:** add filters, pagination, count, and last_page ([#233](https://github.com/nmcassa/letterboxdpy/issues/233)) ([dc019d5](https://github.com/nmcassa/letterboxdpy/commit/dc019d5e99fcdc5ef160c8855efc5603bb6ac4cb))
* **list:** add sort_by, pagination, and last_page support ([#232](https://github.com/nmcassa/letterboxdpy/issues/232)) ([d792bc8](https://github.com/nmcassa/letterboxdpy/commit/d792bc86e0cb89e0f7fa0a3524618cfaec78695f))
* **reviews:** add page and max_pages pagination support ([#231](https://github.com/nmcassa/letterboxdpy/issues/231)) ([c4f6767](https://github.com/nmcassa/letterboxdpy/commit/c4f6767cb5030a0db9c19d78d441dc8123f1fee6))
* **url:** add resolve_short_url, parse_films_url, from_url ([#228](https://github.com/nmcassa/letterboxdpy/issues/228)) ([b94abe4](https://github.com/nmcassa/letterboxdpy/commit/b94abe4a0159ba8a9ba0a6f79acf8219d8af6267))


### Bug Fixes

* **ci:** restrict release-please to upstream repository ([#229](https://github.com/nmcassa/letterboxdpy/issues/229)) ([c98acfd](https://github.com/nmcassa/letterboxdpy/commit/c98acfd36b85e6eefba606dbd3e4233c10dc83fc))
* **url:** read list short url from data attributes ([#234](https://github.com/nmcassa/letterboxdpy/issues/234)) ([6554337](https://github.com/nmcassa/letterboxdpy/commit/6554337babd4bfe25a1635324e3054414e6ecbc5))

## [6.9.0](https://github.com/nmcassa/letterboxdpy/compare/v6.8.0...v6.9.0) (2026-12-26)


### Features

* **types:** add List TypedDicts and fix return types ([#216](https://github.com/nmcassa/letterboxdpy/issues/216)) ([5ffcb81](https://github.com/nmcassa/letterboxdpy/commit/5ffcb8122e11d60dee62eb9b0b18194e055a0ef9))
* **types:** add Movie subpage and Lists TypedDicts ([#218](https://github.com/nmcassa/letterboxdpy/issues/218)) ([59398be](https://github.com/nmcassa/letterboxdpy/commit/59398be280c29c3c7cc4c632205c2dfd0f2b2f65))
* **types:** add py.typed and MovieProfile TypedDicts ([#213](https://github.com/nmcassa/letterboxdpy/issues/213)) ([1448c40](https://github.com/nmcassa/letterboxdpy/commit/1448c4005ce071d2d47feb90c24318deed95541c))
* **types:** add TypedDicts for Search results ([#214](https://github.com/nmcassa/letterboxdpy/issues/214)) ([35bbfb1](https://github.com/nmcassa/letterboxdpy/commit/35bbfb1cad6a27212295594d1192980aa8c5f75e))
* **types:** add UserFilms, Diary, Reviews TypedDicts ([#219](https://github.com/nmcassa/letterboxdpy/issues/219)) ([e3aa827](https://github.com/nmcassa/letterboxdpy/commit/e3aa827e8f567bf26b7460b9f4d1a0a8517d8e93))
* **types:** add UserLists, Network, Tags TypedDicts ([#220](https://github.com/nmcassa/letterboxdpy/issues/220)) ([660c4f1](https://github.com/nmcassa/letterboxdpy/commit/660c4f13874a9fd4d93ef08008b03faf0ff41db3))
* **types:** add Watchlist TypedDicts and ty check ([#217](https://github.com/nmcassa/letterboxdpy/issues/217)) ([fb153d3](https://github.com/nmcassa/letterboxdpy/commit/fb153d39fd4bce69f552de3852c7f1ce3af31913))


### Bug Fixes

* **ci:** sync uv.lock and guard examples scope ([#209](https://github.com/nmcassa/letterboxdpy/issues/209)) ([4cee914](https://github.com/nmcassa/letterboxdpy/commit/4cee91485aeb6557cc50f2e1dea2a2c7e37b2f0c))
* **ci:** use pull_request trigger for PR title check ([#212](https://github.com/nmcassa/letterboxdpy/issues/212)) ([6c61601](https://github.com/nmcassa/letterboxdpy/commit/6c61601097f0529361eb8e2d36b63fe6aba3d194))
* **types:** resolve core, settings, and utils ty checks ([#223](https://github.com/nmcassa/letterboxdpy/issues/223)) ([6790380](https://github.com/nmcassa/letterboxdpy/commit/67903807efc691ea07e39e22f1b8f803cfce85d5))
* **types:** resolve search ty checks and enable full CI ([#225](https://github.com/nmcassa/letterboxdpy/issues/225)) ([b1d6917](https://github.com/nmcassa/letterboxdpy/commit/b1d6917c6fa61c577e6cf65f60db7f343d69cdcc))
* **types:** resolve user and user pages ty checks ([#224](https://github.com/nmcassa/letterboxdpy/issues/224)) ([8daf59d](https://github.com/nmcassa/letterboxdpy/commit/8daf59d2b74c7c45c4d21e74a44172854811881a))
