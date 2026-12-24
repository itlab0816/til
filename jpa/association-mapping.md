# JPA 연관관계 매핑 정리

## 주인

- 테이블은 외래 키 하나로 양방향. 객체의 양방향은 **단방향 두 개**
- 외래 키는 **주인**만 쓴다. 주인 = 외래 키가 있는 테이블의 엔티티(일대다에선 "다" 쪽)
- 반대쪽은 `mappedBy`. 여기에만 추가하면 FK가 안 들어간다
- 양쪽을 함께 맞추는 편의 메서드(`order.addItem(item)`)를 한쪽에 둔다

## 방향

- 기본은 `@ManyToOne` 단방향. 반대 방향 탐색이 꼭 필요할 때 `mappedBy` 추가
- 일대다 단방향(`@OneToMany` + `@JoinColumn`)은 INSERT 뒤 FK를 채우는 **UPDATE가 추가로** 나간다. `@JoinColumn` 없으면 조인 테이블이 생긴다

## 로딩

| 매핑 | 기본 |
|---|---|
| `@ManyToOne`, `@OneToOne` | EAGER |
| `@OneToMany`, `@ManyToMany` | LAZY |

- 전부 `LAZY`로. 함께 필요할 때만 페치 조인·`@EntityGraph`
- EAGER는 JPQL 조회 뒤 하나씩 추가 조회 → 숨은 N+1
- `@OneToOne` 양방향의 `mappedBy` 쪽은 LAZY가 안 듣는다(프록시냐 null이냐 알려면 조회해야 해서)
- FK만 필요하면 `getReferenceById()` — SELECT 없이 프록시

## cascade, orphanRemoval

- 자식의 생명주기를 부모가 **온전히** 가질 때만(주문 ↔ 주문 항목)
- `@ManyToOne`에 `REMOVE` 금지 — 공유된 부모(상품)를 지우려 한다
- `orphanRemoval` 컬렉션은 갈아 끼우지 말고 `clear()` + `addAll()`. 새 리스트로 바꾸면 예외

## 다대다

- `@ManyToMany` 대신 **연결 엔티티**(`@ManyToOne` 두 개)
- 이유: 조인 테이블에 컬럼을 못 더함, `List` 다대다는 하나 빼도 전부 지우고 다시 넣는 경우가 있음

## 양방향 부작용

- 롬복 `@ToString`/`@Data` → 순환으로 `StackOverflowError` + 지연 로딩 연쇄. 연관 필드 제외
- 엔티티를 JSON으로 바로 내보내지 않는다 → DTO
- `equals`/`hashCode`:
  - 생성 ID 기준이면 저장 전 null, 저장 후 hashCode 변경 → Set에서 못 찾음
  - 프록시는 하위 클래스 → `getClass()` 비교 금지, getter로 읽기
  - 비즈니스 키로 비교하거나, ID 비교 + 고정 `hashCode`

## 참조 대신 ID

- 애그리거트 안은 객체 참조, 애그리거트 사이는 `Long memberId` 같은 ID로 잇는 것도 방법

## 블로그 글

자세한 설명: [JPA 심화 4: 연관관계 매핑](https://dev.dduming.com/posts/jpa-association-mapping/)
