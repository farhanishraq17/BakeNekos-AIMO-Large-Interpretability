# Human check for G-M1

Mark each variant `yes` if it asks the same question with the same answer as the original, else `no`, with a one-line reason. 10 per family, chosen by hash, not by quality.

## smt-2025:14|rephrase|c3

**Original**

Professor Matrix Tessellation Laplace is thinking of two positive odd numbers (not necessarily distinct). Given that their product has exactly $15$ positive divisors, compute the smallest possible sum of these two numbers.

**Variant**

Professor Matrix Tessellation Laplace has selected two positive odd integers (they may be equal). If their product possesses precisely $15$ positive divisors, determine the least possible sum of the pair.

Answer-preserving: `yes / no` — reason:

## tm2:1c053a12eaaa|rephrase|c3

**Original**

An isosceles trapezoid has an inscribed circle tangent to each of its four sides. The radius of the circle is $3$, and the area of the trapezoid is $72$. Let the parallel sides of the trapezoid have lengths $r$ and $s$, with $r \neq s$. Find $r^2+s^2$

**Variant**

An isosceles trapezoid is circumscribed about a circle that touches all four of its sides. Given that the circle's radius is $3$ and the trapezoid's area is $72$, denote the lengths of the parallel sides as $r$ and $s$, where $r \neq s$. Compute $r^2+s^2$.

Answer-preserving: `yes / no` — reason:

## hmmt-feb-2025:9|rephrase|c2

**Original**

Let $f$ be the unique polynomial of degree at most $2026$ such that for all $n \in\{1,2,3, \ldots, 2027\}$,
$$
f(n)= \begin{cases}1 & \text { if } n \text { is a perfect square } \\ 0 & \text { otherwise }\end{cases}
$$

Suppose that $\frac{a}{b}$ is the coefficient of $x^{2025}$ in $f$, where $a$ and $b$ are integers such that $\operatorname{gcd}(a, b)=1$. Compute the unique integer $r$ between $0$ and $2026$ (inclusive) such that $a-r b$ is divisible by $2027$. (Note that $2027$ is prime.)

**Variant**

Let \(f\) denote the unique polynomial of degree at most 2026 satisfying, for every \(n\in\{1,2,3,\ldots ,2027\}\),

\[
f(n)=
\begin{cases}
1 & \text{if } n \text{ is a perfect square},\\
0 & \text{otherwise}.
\end{cases}
\]

If \(\frac{a}{b}\) is the coefficient of \(x^{2025}\) in \(f\), with \(a\) and \(b\) coprime integers, determine the unique integer \(r\) with \(0\le r\le 2026\) for which \(a-rb\) is divisible by 2027. (Note that 2027 is prime.)

Answer-preserving: `yes / no` — reason:

## smt-2025:14|rephrase|c0

**Original**

Professor Matrix Tessellation Laplace is thinking of two positive odd numbers (not necessarily distinct). Given that their product has exactly $15$ positive divisors, compute the smallest possible sum of these two numbers.

**Variant**

Professor Matrix Tessellation Laplace has chosen two positive odd integers (they may be equal). Knowing that their product possesses precisely $15$ positive divisors, determine the minimum possible value of their sum.

Answer-preserving: `yes / no` — reason:

## smt-2025:13|rephrase|c1

**Original**

In a $3 \times 3$ grid, exactly one of the two possible diagonals is drawn in each of the nine cells. Compute the number of ways to choose the diagonals such that there is a continuous path along diagonals from the bottom-left vertex to the top-right vertex.

**Variant**

A $3 \times 3$ grid has exactly one of its two possible diagonals drawn in each of the nine cells. Determine how many ways there are to select the diagonals so that a continuous path exists along them from the bottom-left vertex to the top-right vertex.

Answer-preserving: `yes / no` — reason:

## brumo-2025:8|rephrase|c2

**Original**

Let $f(n)$ be the number obtained by increasing every prime factor in $f$ by one. For instance, $f(12)=(2+1)^{2}(3+1)=36$. What is the lowest $n$ such that $6^{2025}$ divides $f^{(n)}(2025)$, where $f^{(n)}$ denotes the $n$th iteration of $f$ ?

**Variant**

Define \(f(n)\) as the number formed by adding one to each of its prime factors. For example, \(f(12)=(2+1)^{2}(3+1)=36\). Find the smallest \(n\) for which \(6^{2025}\) divides \(f^{(n)}(2025)\), with \(f^{(n)}\) representing the \(n\)th application of \(f\).

Answer-preserving: `yes / no` — reason:

## smt-2025:47|rephrase|c1

**Original**

Compute the sum of the real roots of $\left(x^{2}+16 x+48\right)\left(x^{2}+24 x+128\right)=44^{2^{2025}}$. (Roots are counted with multiplicity.)

**Variant**

Find the sum of the real roots of the equation \(\left(x^{2}+16 x+48\right)\left(x^{2}+24 x+128\right)=44^{2^{2025}}\), counting roots with multiplicity.

Answer-preserving: `yes / no` — reason:

## tm2:b93905359e1a|rephrase|c1

**Original**

Patrick started walking at a constant rate along a straight road from school to the park.
One hour after Patrick left, Tanya started running along the same road from school to the park.
One hour after Tanya left, Jose started bicycling along the same road from school to the park.
Tanya ran at a constant rate of $2$ miles per hour faster than Patrick walked,
Jose bicycled at a constant rate of $7$ miles per hour faster than Tanya ran,
and all three arrived at the park at the same time.
The distance from the school to the park is $\frac{m}{n}$ miles,
where $m$ and $n$ are relatively prime positive integers. Find $m + n$.

**Variant**

Patrick set out at a steady pace along a straight path from the school to the park.
Exactly one hour after Patrick’s departure, Tanya began running along the same path from the school to the park.
Exactly one hour after Tanya’s departure, Jose started riding a bicycle along the same path from the school to the park.
Tanya’s constant running speed exceeded Patrick’s walking speed by 2 miles per hour,
Jose’s constant cycling speed exceeded Tanya’s running speed by 7 miles per hour,
and all three reached the park simultaneously.
The school-to-park distance is $\frac{m}{n}$ miles,
with $m$ and $n$ relatively prime positive integers. Compute $m + n$.

Answer-preserving: `yes / no` — reason:

## tm2:de9f9b5f7e8e|rephrase|c1

**Original**

Find the sum of all real numbers $r$ such that there is at least one point where the circle with radius $r$ centered at $(1, 79)$ is tangent to the parabola with equation $y = \frac{1}{2}(x-1)^2 - 6.$

**Variant**

Determine the total of all real numbers \( r \) for which the circle of radius \( r \) centered at \( (1, 79) \) touches the parabola given by \( y = \frac{1}{2}(x-1)^2 - 6 \) at one or more points.

Answer-preserving: `yes / no` — reason:

## aime-2025:24|rephrase|c2

**Original**

There are $n$ values of $x$ in the interval $0 < x < 2\pi$ where $f(x) = \sin\left(7\pi \cdot \sin(5x)\right) = 0$. For $t$ of these $n$ values of $x$, the graph of $y = f(x)$ is tangent to the $x$-axis. Find $n + t$.

**Variant**

In the open interval \(0 < x < 2\pi\), the equation \(f(x) = \sin\left(7\pi \cdot \sin(5x)\right) = 0\) has \(n\) solutions. Among these \(n\) values of \(x\), the graph of \(y = f(x)\) touches the \(x\)-axis tangentially for \(t\) of them. Compute \(n + t\).

Answer-preserving: `yes / no` — reason:

## smt-2025:13|rename|c4

**Original**

In a $3 \times 3$ grid, exactly one of the two possible diagonals is drawn in each of the nine cells. Compute the number of ways to choose the diagonals such that there is a continuous path along diagonals from the bottom-left vertex to the top-right vertex.

**Variant**

In a \(3 \times 3\) lattice, exactly one of the two possible diagonals is drawn in each of the nine squares. Compute the number of ways to choose the diagonals such that there is a continuous path along diagonals from the lower-left corner to the upper-right corner.

Answer-preserving: `yes / no` — reason:

## aime-2025:19|rename|c1

**Original**

The product
$$\prod_{k=4}^{63} \frac{\log_k \left(5^{k^2 - 1}\right)}{\log_{k+1} \left(5^{k^2 - 4}\right)} = \frac{\log_4 (5^{15})}{\log_5 (5^{12})} \cdot \frac{\log_5 (5^{24})}{\log_6 (5^{21})} \cdot \frac{\log_6 (5^{35})}{\log_7 (5^{32})} \dots \frac{\log_{63} (5^{3968})}{\log_{64} (5^{3965})}$$
is equal to $\frac{m}{n}$, where $m$ and $n$ are relatively prime positive integers. Find $m + n$.

**Variant**

The product

\[\prod_{j=4}^{63} \frac{\log_j \left(7^{j^2 - 1}\right)}{\log_{j+1} \left(7^{j^2 - 4}\right)} = \frac{\log_4 (7^{15})}{\log_5 (7^{12})} \cdot \frac{\log_5 (7^{24})}{\log_6 (7^{21})} \cdot \frac{\log_6 (7^{35})}{\log_7 (7^{32})} \dots \frac{\log_{63} (7^{3968})}{\log_{64} (7^{3965})}\]

is equal to \(\frac{p}{q}\), where \(p\) and \(q\) are relatively prime positive integers. Find \(p + q\).

Answer-preserving: `yes / no` — reason:

## smt-2025:16|rename|c4

**Original**

Define the function $f(n)$ to be the remainder when $\binom{n}{20}$ is divided by $23$. Find $f(20)+f(21)+$ $\cdots+f(2023)$.

**Variant**

Define the function \(g(m)\) to be the remainder when \(\binom{m}{20}\) is divided by \(23\). Find \(g(20)+g(21)+\) \(\cdots+g(2023)\).

Answer-preserving: `yes / no` — reason:

## cmimc-2025:37|rename|c2

**Original**

The binomial coefficient $\binom{n}{k}$ can be defined as the coefficient of $x^{k}$ in the expansion of $(1+x)^{n}$. Similarly, define the trinomial coefficient $\binom{n}{k}_{3}$ as the coefficient of $x^{k}$ in the expansion of $(1+x+$ $\left.x^{2}\right)^{n}$.
Determine the number of integers $k$ with $0 \leq k \leq 4048$ such that $\binom{2024}{k}_{3} \equiv 1 \bmod 3$.

**Variant**

The binomial coefficient \(\binom{m}{j}\) can be defined as the coefficient of \(y^{j}\) in the expansion of \((1+y)^{m}\). Similarly, define the trinomial coefficient \(\binom{m}{j}_{3}\) as the coefficient of \(y^{j}\) in the expansion of \((1+y+y^{2})^{m}\).
Determine the number of integers \(j\) with \(0 \leq j \leq 4048\) such that \(\binom{2024}{j}_{3} \equiv 1 \bmod 3\).

Answer-preserving: `yes / no` — reason:

## aime-2025:17|rename|c1

**Original**

Find the sum of all positive integers $n$ such that $n+2$ divides the product $3(n+3)(n^2+9)$.

**Variant**

Find the sum of all positive integers \(k\) such that \(k+2\) divides the product \(3(k+3)(k^2+9)\).

Answer-preserving: `yes / no` — reason:

## smt-2025:40|rename|c2

**Original**

For each positive integer $n$, define the coloring $C_{n}$ as a coloring of all lattice points (i.e. points with integer coordinates) on the plane such that any two points $A=\left(A_{x}, A_{y}\right), B=\left(B_{x}, B_{y}\right)$ have the same color if and only if $A_{x}+A_{y}$ and $B_{x}+B_{y}$ have the same remainder when divided by $n$. A positive integer $n$ is called broken if in the coloring $C_{n}$ there exist two points of different color and Euclidean distance a positive integer divisible by $n$. Find the sum of all broken positive integers less than or equal to $50$.

**Variant**

For each positive integer \(k\), define the coloring \(D_{k}\) as a coloring of all lattice points (i.e. points with integer coordinates) on the plane such that any two points \(P=\left(P_{x}, P_{y}\right), Q=\left(Q_{x}, Q_{y}\right)\) have the same color if and only if \(P_{x}+P_{y}\) and \(Q_{x}+Q_{y}\) have the same remainder when divided by \(k\). A positive integer \(k\) is called cracked if in the coloring \(D_{k}\) there exist two points of different color and Euclidean distance a positive integer divisible by \(k\). Find the sum of all cracked positive integers less than or equal to \(50\).

Answer-preserving: `yes / no` — reason:

## tm2:3f23a5b7d61a|rename|c1

**Original**

Find the number of integers less than or equal to 100 that are equal to $a+b+ab$ for some choice of distinct positive integers a and b.

**Variant**

Find the number of integers less than or equal to 100 that are equal to \(x+y+xy\) for some choice of distinct positive integers x and y.

Answer-preserving: `yes / no` — reason:

## tm2:79f835e18839|rename|c1

**Original**

Let $\triangle ABC$ be a triangle with $D$ on $\overline{BC}$ such that $\overline{AD}$ bisects $\angle BAC.$ Let $\omega$ be the circle that passes through $A$ and is tangent to segment $\overline{BC}$ at $D.$ Let $E \neq A$ and $F \neq A$ be the intersections of $\omega$ with segments $\overline{AB}$ and $\overline{AC},$ respectively. Suppose that $AB = 1628, AC = 932,$ and all of $AE, AF, BD,$ and $CD$ are positive integers. Find the sum of all possible values of $BC.$

**Variant**

Let \(\triangle PQR\) be a triangle with \(S\) on \(\overline{QR}\) such that \(\overline{PS}\) bisects \(\angle QPR.\) Let \(\gamma\) be the circle that passes through \(P\) and is tangent to segment \(\overline{QR}\) at \(S.\) Let \(T \neq P\) and \(U \neq P\) be the intersections of \(\gamma\) with segments \(\overline{PQ}\) and \(\overline{PR},\) respectively. Suppose that \(PQ = 1628, PR = 932,\) and all of \(PT, PU, QS,\) and \(RS\) are positive integers. Find the sum of all possible values of \(QR.\)

Answer-preserving: `yes / no` — reason:

## tm2:4640f89c3952|rename|c2

**Original**

A real number $x$ satisfies $\sqrt[20]{x^{\log_{2026}x}}=26x$.
What is the number of positive divisors of the product of all possible positive values of $x$?

**Variant**

A real number $y$ satisfies \(\sqrt[20]{y^{\log_{2026}y}}=26y\).
What is the number of positive divisors of the product of all possible positive values of $y$?

Answer-preserving: `yes / no` — reason:

## cmimc-2025:33|rename|c0

**Original**

Let $f(x)=x^{4}-4 x^{2}+2$. Find the smallest natural $n \in \mathbb{N}$ such that there exists $k, c \in \mathbb{N}$ with

$$
\left|f^{k}\left(\frac{n^{2}+1}{n}\right)-c^{144}\right|<\frac{1}{100} .
$$

**Variant**

Let \(g(y)=y^{4}-4 y^{2}+2\). Find the smallest natural \(m \in \mathbb{N}\) such that there exists \(l, d \in \mathbb{N}\) with

\[
\left|g^{l}\left(\frac{m^{2}+1}{m}\right)-d^{144}\right|<\frac{1}{100} .
\]

Answer-preserving: `yes / no` — reason:

## hmmt-nov-2025:12|domain|c1

**Original**

Uranus has $29$ known moons. Each moon is blue, icy, or large, though some moons may have several of these characteristics. There are $10$ moons which are blue but not icy, $8$ moons which are icy but not large, and $6$ moons which are large but not blue. Compute the number of moons which are simultaneously blue, icy, and large.

**Variant**

A space station has 29 crew members. Each crew member is a pilot, an engineer, or a scientist, though some crew members may have several of these roles. There are 10 crew members who are pilots but not engineers, 8 crew members who are engineers but not scientists, and 6 crew members who are scientists but not pilots. Compute the number of crew members who are simultaneously pilots, engineers, and scientists.

Answer-preserving: `yes / no` — reason:

## brumo-2025:8|domain|c4

**Original**

Let $f(n)$ be the number obtained by increasing every prime factor in $f$ by one. For instance, $f(12)=(2+1)^{2}(3+1)=36$. What is the lowest $n$ such that $6^{2025}$ divides $f^{(n)}(2025)$, where $f^{(n)}$ denotes the $n$th iteration of $f$ ?

**Variant**

Let \(f(n)\) be the number obtained by increasing every prime factor in \(n\) by one. For instance, \(f(12)=(2+1)^{2}(3+1)=36\). What is the lowest \(n\) such that \(6^{2025}\) divides \(f^{(n)}(2025)\), where \(f^{(n)}\) denotes the \(n\)th iteration of \(f\)?

Answer-preserving: `yes / no` — reason:

## smt-2025:13|domain|c2

**Original**

In a $3 \times 3$ grid, exactly one of the two possible diagonals is drawn in each of the nine cells. Compute the number of ways to choose the diagonals such that there is a continuous path along diagonals from the bottom-left vertex to the top-right vertex.

**Variant**

A 3×3 section of a warehouse floor is tiled with nine square tiles. Each tile has exactly one of its two possible diagonals painted as a slip-resistant strip. Compute the number of ways to choose the strips such that a worker can walk continuously along the strips from the bottom-left corner of the section to the top-right corner.

Answer-preserving: `yes / no` — reason:

## tm2:ca873e52fbda|domain|c3

**Original**

Let $N$ be the number of positive integer divisors of $17017^{17}$ that leave a remainder of $5$ when divided by $12$. Find $N$.

**Variant**

A factory labels every item it produces with a serial number that is a positive integer divisor of \(17017^{17}\). Each item is then packed into a crate whose number is the remainder when the serial number is divided by 12. Find the number \(N\) of items packed into crates numbered 5.

Answer-preserving: `yes / no` — reason:

## tm2:49981d06f65d|domain|c1

**Original**

Triangle $ABC$ has side length $AB = 20$ and circumradius $R = 26$. Let $D$ be the foot of the perpendicular from $C$ to the line $AB$. What is the greatest possible length of segment $CD$?

**Variant**

A triangular plot of land $ABC$ has fence side $AB = 20$ meters and is inscribed in a circular park of radius $R = 26$ meters. Let $D$ be the point where a straight irrigation channel from corner $C$ meets the fence $AB$ at a right angle. What is the greatest possible length of the irrigation channel $CD$?

Answer-preserving: `yes / no` — reason:

## tm2:cd15d0c0441c|domain|c3

**Original**

The Fibonacci numbers are defined as follows: $F_0 = 0$, $F_1 = 1$, and $F_{n+1} = F_n + F_{n-1}$ for $n \geq 1$.
There are $N$ positive integers $n$ strictly less than $10^{101}$ such that $n^2 + (n+1)^2$ is a multiple of 5
but $F_{n-1}^2 + F_n^2$ is not. How many prime factors does $N$ have, counted with multiplicity?

**Variant**

A colony of space algae reproduces daily. Let \(F_0 = 0\), \(F_1 = 1\), and \(F_{n+1} = F_n + F_{n-1}\) for \(n \geq 1\) represent the number of algae cells on day \(n\). There are \(N\) positive integers \(n\) strictly less than \(10^{101}\) such that the combined mass of algae on days \(n\) and \(n+1\) (measured in special units where mass equals \(n^2 + (n+1)^2\)) is a multiple of 5, but the sum of the squares of the algae counts on days \(n-1\) and \(n\) is not a multiple of 5. How many prime factors does \(N\) have, counted with multiplicity?

Answer-preserving: `yes / no` — reason:

## hmmt-feb-2025:2|domain|c3

**Original**

Mark writes the expression $\sqrt{\underline{a b c d}}$ on the board, where $\underline{a b c d}$ is a four-digit number and $a \neq 0$. Derek, a toddler, decides to move the $a$, changing Mark's expression to $a \sqrt{\underline{b c d}}$. Surprisingly, these two expressions are equal. Compute the only possible four-digit number $\underline{a b c d}$.

**Variant**

A factory labels its premium gearboxes with four-digit serial numbers $\underline{a b c d}$ ($a \neq 0$).  
The quality score printed on the crate is $\sqrt{\underline{a b c d}}$.  
During shipping, the first digit sticker falls off, landing on the radical symbol, so the crate now reads $a \sqrt{\underline{b c d}}$.  
Remarkably, the altered score equals the original score.  
Compute the only possible four-digit serial number $\underline{a b c d}$.

Answer-preserving: `yes / no` — reason:

## smt-2025:12|domain|c3

**Original**

Compute the number of five letter words that can be formed from $a, b$, and $c$ such that neither $a b$ nor $a c$ appears in the word. For example, $b c b a a$ would be valid but $a a b c b$ would be invalid.

**Variant**

A robot moves along a track divided into five consecutive segments.  Each segment can be painted one of three colors: amber (A), blue (B), or crimson (C).  Compute the number of five-segment colorings the robot can encounter such that neither the sequence A immediately followed by B nor the sequence A immediately followed by C ever appears.  For example, the coloring B C B A A would be valid, but the coloring A A B C B would be invalid.

Answer-preserving: `yes / no` — reason:

## tm2:a2c3d45c9820|domain|c3

**Original**

On a blackboard, Ken starts off by writing a positive integer $n$ and then applies the following move until he first reaches $1$. Given that the number on the board is $m$, he chooses a base $b$, where $2 \leq b \leq m$, and considers the unique base-$b$ representation of $m$,
\begin{equation*}
    m = \sum_{k = 0}^\infty a_k \cdot b^k
\end{equation*}
where $a_k$ are non-negative integers and $0 \leq a_k < b$ for each $k$. Ken then erases $m$ on the blackboard and replaces it with $\sum\limits_{k = 0}^\infty a_k$.

Across all choices of $1 \leq n \leq 10^{10^5}$, the largest possible number of moves Ken could make is $M$. What is the remainder when $M$ is divided by $10^{5}$?

**Variant**

A factory starts with a stockpile of \(n\) identical widgets and runs the following process until only one widget remains.  
When the current stock is \(m\) widgets, the foreman picks a crate size \(b\) with \(2 \le b \le m\), packs the widgets into as many full crates as possible (each crate holds \(b\) widgets), and records the exact packing by the infinite sum

\[
m = \sum_{k=0}^\infty a_k \cdot b^k
\]

where every \(a_k\) is the number of leftover widgets after filling all crates of size \(b^{k+1}\), so \(0 \le a_k < b\).  
He then discards all crates and sets the new stock to the total number of loose widgets left over:

\[
\sum_{k=0}^\infty a_k.
\]

Across all initial stockpiles \(1 \le n \le 10^{10^5}\), the largest possible number of packing steps the factory can perform is \(M\).  
What is the remainder when \(M\) is divided by \(10^5\)?

Answer-preserving: `yes / no` — reason:

## smt-2025:49|domain|c2

**Original**

Compute the number of integers between $1$ and $2025$ inclusive that cannot be represented as $x(\lceil x\rceil+\lfloor x\rfloor)$ for any positive real number $x$.

**Variant**

A factory produces toy bricks in batches. Each batch is labeled with a positive real number \(x\) that indicates its "size multiplier." The number of bricks in such a batch is given by \(x(\lceil x\rceil+\lfloor x\rfloor)\). Compute how many integers from 1 to 2025 inclusive cannot appear as the brick count of any batch.

Answer-preserving: `yes / no` — reason:

## tm2:f952eeb78b2a|distract|c2

**Original**

Let $ABC$ be a triangle with $BC=108$, $CA=126$, and $AB=39$. Point $X$ lies on segment $AC$ such that $BX$ 
bisects $\angle CBA$. Let $\omega$ be the circumcircle of triangle $ABX$. Let $Y$ be a point on $\omega$ different 
from $X$ such that $CX=CY$. Line $XY$ meets $BC$ at $E$. The length of the segment $BE$ can be written 
as $\frac{m}{n}$, where $m$ and $n$ are coprime positive integers. Find $m+n$.

**Variant**

Let \(ABC\) be a triangle with \(BC=108\), \(CA=126\), and \(AB=39\). Point \(X\) lies on segment \(AC\) such that \(BX\) 
bisects \(\angle CBA\). Let \(\omega\) be the circumcircle of triangle \(ABX\). Let \(Y\) be a point on \(\omega\) different 
from \(X\) such that \(CX=CY\). Line \(XY\) meets \(BC\) at \(E\). The length of the segment \(BE\) can be written 
as \(\frac{m}{n}\), where \(m\) and \(n\) are coprime positive integers. Find \(m+n\).

Answer-preserving: `yes / no` — reason:

## tm2:f952eeb78b2a|distract|c3

**Original**

Let $ABC$ be a triangle with $BC=108$, $CA=126$, and $AB=39$. Point $X$ lies on segment $AC$ such that $BX$ 
bisects $\angle CBA$. Let $\omega$ be the circumcircle of triangle $ABX$. Let $Y$ be a point on $\omega$ different 
from $X$ such that $CX=CY$. Line $XY$ meets $BC$ at $E$. The length of the segment $BE$ can be written 
as $\frac{m}{n}$, where $m$ and $n$ are coprime positive integers. Find $m+n$.

**Variant**

Let \(ABC\) be a triangle with \(BC=108\), \(CA=126\), and \(AB=39\). The area of triangle \(ABC\) is 2106. Point \(X\) lies on segment \(AC\) such that \(BX\) 
bisects \(\angle CBA\). Let \(\omega\) be the circumcircle of triangle \(ABX\). Let \(Y\) be a point on \(\omega\) different 
from \(X\) such that \(CX=CY\). Line \(XY\) meets \(BC\) at \(E\). The length of the segment \(BE\) can be written 
as \(\frac{m}{n}\), where \(m\) and \(n\) are coprime positive integers. Find \(m+n\).

Answer-preserving: `yes / no` — reason:

## tm2:f952eeb78b2a|distract|c0

**Original**

Let $ABC$ be a triangle with $BC=108$, $CA=126$, and $AB=39$. Point $X$ lies on segment $AC$ such that $BX$ 
bisects $\angle CBA$. Let $\omega$ be the circumcircle of triangle $ABX$. Let $Y$ be a point on $\omega$ different 
from $X$ such that $CX=CY$. Line $XY$ meets $BC$ at $E$. The length of the segment $BE$ can be written 
as $\frac{m}{n}$, where $m$ and $n$ are coprime positive integers. Find $m+n$.

**Variant**

Let $ABC$ be a triangle with $BC=108$, $CA=126$, and $AB=39$. Point $X$ lies on segment $AC$ such that $BX$ 
bisects $\angle CBA$. Let $\omega$ be the circumcircle of triangle $ABX$. Let $Y$ be a point on $\omega$ different 
from $X$ such that $CX=CY$. Line $XY$ meets $BC$ at $E$. The length of the segment $BE$ can be written 
as $\frac{m}{n}$, where $m$ and $n$ are coprime positive integers. Find $m+n$. (The inradius of triangle $ABC$ is $\frac{45\sqrt{231}}{22}$.)

Answer-preserving: `yes / no` — reason:

## hmmt-nov-2025:11|distract|c0

**Original**

Mark has two one-liter flasks: flask A and flask B. Initially, flask A is fully filled with liquid mercury, and flask B is partially filled with liquid gallium. Mark pours the contents of flask A into flask B until flask B is full. Then, he mixes the contents of flask B and pours it back into flask A until flask A is full again. Given that the mixture in flask B is now $30\%$ mercury, and the mixture in flask A is $x\%$ mercury, compute $x$.

**Variant**

Mark has two one-liter flasks: flask A and flask B. Initially, flask A is fully filled with liquid mercury, and flask B is partially filled with liquid gallium. The density of mercury at room temperature is 13.6 g/mL, while that of gallium is 6.0 g/mL. Mark pours the contents of flask A into flask B until flask B is full. Then, he mixes the contents of flask B and pours it back into flask A until flask A is full again. Given that the mixture in flask B is now $30\%$ mercury, and the mixture in flask A is $x\%$ mercury, compute $x$.

Answer-preserving: `yes / no` — reason:

## tm2:2a6c7e39d21b|distract|c1

**Original**

Find the sum of the terms at position $10$ of all arithmetic sequences of integers that have first term equal to $4$ and include both $24$ and $34$ as terms.

**Variant**

Find the sum of the terms at position $10$ of all arithmetic sequences of integers that have first term equal to $4$ and include both $24$ and $34$ as terms. (Note that the number $24$ is also the smallest integer with exactly eight positive divisors.)

Answer-preserving: `yes / no` — reason:

## smt-2025:11|distract|c3

**Original**

The boxes in the expression below are filled with the numbers $3,4,5,6$, and $7$, so that each number is used exactly once, and the value of the expression is a prime number. Compute the value of the expression.

$$
\square \times \square \times \square+\square \times \square
$$

**Variant**

The boxes in the expression below are filled with the numbers $3,4,5,6$, and $7$, so that each number is used exactly once, and the value of the expression is a prime number. Compute the value of the expression.

An observer notes that the sum of all five numbers is 25.

$$
\square \times \square \times \square+\square \times \square
$$

Answer-preserving: `yes / no` — reason:

## smt-2025:31|distract|c0

**Original**

The Stanford Tree buys $15$ eggs to bake a cake. Unfortunately, $n$ of these eggs are stale and one additional egg is rotten. The recipe requires the Tree to choose $3$ eggs from the lot. A combination is called bad if it contains at least one stale egg and no rotten eggs and awful if it contains the rotten egg (even if no other eggs are stale). Let $x$ denote the number of bad combinations and $y$ denote the number of awful combinations. Given that the ratio of $x$ to $y$ is $40: 13$, compute $n$.

**Variant**

The Stanford Tree buys $15$ eggs to bake a cake. Unfortunately, $n$ of these eggs are stale and one additional egg is rotten. The recipe requires the Tree to choose $3$ eggs from the lot. A combination is called bad if it contains at least one stale egg and no rotten eggs and awful if it contains the rotten egg (even if no other eggs are stale). Let $x$ denote the number of bad combinations and $y$ denote the number of awful combinations. Given that the ratio of $x$ to $y$ is $40: 13$, compute $n$. (The Tree also has 4 cups of flour, but this is not needed for the recipe.)

Answer-preserving: `yes / no` — reason:

## cmimc-2025:33|distract|c2

**Original**

Let $f(x)=x^{4}-4 x^{2}+2$. Find the smallest natural $n \in \mathbb{N}$ such that there exists $k, c \in \mathbb{N}$ with

$$
\left|f^{k}\left(\frac{n^{2}+1}{n}\right)-c^{144}\right|<\frac{1}{100} .
$$

**Variant**

Let \(f(x)=x^{4}-4 x^{2}+2\). The function \(f\) is even, i.e. \(f(-x)=f(x)\). Find the smallest natural \(n \in \mathbb{N}\) such that there exists \(k, c \in \mathbb{N}\) with

\[
\left|f^{k}\left(\frac{n^{2}+1}{n}\right)-c^{144}\right|<\frac{1}{100} .
\]

Answer-preserving: `yes / no` — reason:

## hmmt-feb-2026:21|distract|c0

**Original**

Let $ABCD$ and $WXYZ$ be squares such that $W$ lies on segment $\overline{AD}$, $X$ lies on segment $\overline{AB}$, and points $Y$ and $Z$ lie strictly inside $ABCD$. Given that $AW = 4$, $AX = 5$, and $AB = 12$, compute the area of triangle $\triangle BCY$.

**Variant**

Let \(ABCD\) and \(WXYZ\) be squares such that \(W\) lies on segment \(\overline{AD}\), \(X\) lies on segment \(\overline{AB}\), and points \(Y\) and \(Z\) lie strictly inside \(ABCD\). A nearby fountain sprays water in a perfect circle of radius 3 meters, though this has no effect on the squares. Given that \(AW = 4\), \(AX = 5\), and \(AB = 12\), compute the area of triangle \(\triangle BCY\).

Answer-preserving: `yes / no` — reason:

## tm2:2a6c7e39d21b|distract|c2

**Original**

Find the sum of the terms at position $10$ of all arithmetic sequences of integers that have first term equal to $4$ and include both $24$ and $34$ as terms.

**Variant**

Find the sum of the terms at position $10$ of all arithmetic sequences of integers that have first term equal to $4$ and include both $24$ and $34$ as terms. (A curious student once noticed that the number 4 is the smallest composite number that is not a perfect square.)

Answer-preserving: `yes / no` — reason:

## smt-2025:22|typos|t3

**Original**

We have a $5 \times 5 \times 5$ cube made up of $1 \times 1 \times 1$ cardinal red and transparent pieces. When looking at the cube, we always see a cardinal red piece if it is behind any transparent pieces. When viewing each face straight-on, we can see the letters S, M, T on the top, front, and right side, respectively (as arranged in the diagram). The three other empty sides solely serve the purpose to show which faces of the cube are important and how they are positioned relative to each other. Compute the maximum possible number of cardinal red pieces within this cube. 

             _____
            |+++++|
            |+----|
            |+++++|
            |----+|
            |+++++|
 _____ _____ _____ _____       
|-----|-----|+++++|+++++|
|-----|-----|+-+-+|--+--|
|-----|-----|+-+-+|--+--|
|-----|-----|+-+-+|--+--|
|-----|-----|+-+-+|--+--|
 _____ _____ _____ _____ 
            |-----|
            |-----|
            |-----|
            |-----|
            |-----|
             _____

**Variant**

We have a $5 \times 5 \times 5$ cube made up of $1 \times 1 \times 1$ cardinal red and transparent pieces. When looking at the cube, we always see a cardinal red piece if it is behind any transparent pieces. When viewing each face straight-on, we can see the letters S, M, T on the top, front, and right side, respeftively (as arranged in the diagram). The three other empy sides solely serve the purpose to show wihch faces of the cube are important and how thye are positioned relative to each other. Compute the maximum possible number of cqrdinal red pieces within tis cube. 

             _____
            |+++++|
            |+----|
            |+++++|
            |----+|
            |+++++|
 _____ _____ _____ _____       
|-----|-----|+++++|+++++|
|-----|-----|+-+-+|--+--|
|-----|-----|+-+-+|--+--|
|-----|-----|+-+-+|--+--|
|-----|-----|+-+-+|--+--|
 _____ _____ _____ _____ 
            |-----|
            |-----|
            |-----|
            |-----|
            |-----|
             _____

Answer-preserving: `yes / no` — reason:

## brumo-2025:7|typos|t3

**Original**

Bruno the Bear is tasked to organize $16$ identical brown balls into $7$ bins labeled 1-7. He must distribute the balls among the bins so that each odd-labeled bin contains an odd number of balls, and each even-labeled bin contains an even number of balls (with $0$ considered even). In how many ways can Bruno do this?

**Variant**

Bruno the Brar is tasked to organize $16$ identical brown balls into $7$ bnis labeled 1-7. He must distribute the balls among the bins so that each odd-labeled bin contains an odd number of blls, and each even-labeled bin contains an even number of balls (wiyh $0$ considered even). In how many ways can Bruno do this?

Answer-preserving: `yes / no` — reason:

## olympiadbench-en:2966|typos|t3

**Original**

Let $T=9$. The sequence $a_{1}, a_{2}, a_{3}, \ldots$ is an arithmetic progression, $d$ is the common difference, $a_{T}=10$, and $a_{K}=2010$, where $K>T$. If $d$ is an integer, compute the value of $K$ such that $|K-d|$ is minimal.

**Variant**

Let $T=9$. The sequence $a_{1}, a_{2}, a_{3}, \ldots$ is an arithmetic progression, $d$ is the common difference, $a_{T}=10$, and $a_{K}=2010$, where $K>T$. If $d$ is an integer, compute the value of $K$ scuh taht $|K-d|$ is minimal.

Answer-preserving: `yes / no` — reason:

## amc-validation:29:180f13e8|typos|t2

**Original**

A rectangular box $P$ has distinct edge lengths $a$, $b$, and $c$. The sum of the lengths of all $12$ edges of $P$ is $13$, the areas of all $6$ faces of $P$ is $\frac{11}{2}$, and the volume of $P$ is $\frac{1}{2}$. Find the length of the longest interior diagonal connecting two vertices of $P$. The final answer can be written in the form $\frac{m}{n}$, where $m$ and $n$ are relatively prime positive integers. What is $m+n$?

**Variant**

A rectangular box $P$ has distinct edge lengths $a$, $b$, and $c$. The sum of the lengths of all $12$ edges of $P$ is $13$, the areas of all $6$ faces of $P$ is $\frac{11}{2}$, and the volume of $P$ is $\frac{1}{2}$. Find the length of the longest interior diagonal connecting two vertices of $P$. The final ansswer can be writtten in the form $\frac{m}{n}$, where $m$ and $n$ are relatively prime posiive integers. What is $m+n$?

Answer-preserving: `yes / no` — reason:

## olympiadbench-en:2801|typos|t3

**Original**

Let $T=11$. In ARMLvania, license plates use only the digits 1-9, and each license plate contains exactly $T-3$ digits. On each plate, all digits are distinct, and for all $k \leq T-3$, the $k^{\text {th }}$ digit is at least $k$. Compute the number of valid ARMLvanian license plates.

**Variant**

Let $T=11$. In ARMLvania, license plates use only the digits 1-9, and each license plate contains exactly $T-3$ digits. On each plate, all digits are disttinct, and for all $k \leq T-3$, the $k^{\text {th }}$ diggit is at least $k$. Compute the number of valid ARMLvanian license plates.

Answer-preserving: `yes / no` — reason:

## olympiadbench-en:2350|typos|t2

**Original**

Let $f(n)$ be the number of positive integers that have exactly $n$ digits and whose digits have a sum of 5. Determine, with proof, how many of the 2014 integers $f(1), f(2), \ldots, f(2014)$ have a units digit of 1 .

**Variant**

Let $f(n)$ be the number of positive integers that havve exactly $n$ digits and whose digits have a sum of 5. Determine, with proof, how many of the 2014 integers $f(1), f(2), \ldots, f(2014)$ have a units dgit of 1 .

Answer-preserving: `yes / no` — reason:

## olympiadbench-en:2651|typos|t1

**Original**

$\quad$ Let $T=40$. If $x+9 y=17$ and $T x+(T+1) y=T+2$, compute $20 x+14 y$.

**Variant**

$\quad$ Let $T=40$. If $x+9 y=17$ and $T x+(T+1) y=T+2$, copmute $20 x+14 y$.

Answer-preserving: `yes / no` — reason:

## amc-validation:1:5cb3fafb|typos|t2

**Original**

Positive real numbers $x$ and $y$ satisfy $y^3=x^2$ and $(y-x)^2=4y^2$. What is $x+y$?

**Variant**

Posutive real numbes $x$ and $y$ satisfy $y^3=x^2$ and $(y-x)^2=4y^2$. What is $x+y$?

Answer-preserving: `yes / no` — reason:

## aime-2024:2024-II-11|typos|t0

**Original**

Find the number of triples of nonnegative integers $(a,b,c)$ satisfying $a + b + c = 300$ and \[a^2b + a^2c + b^2a + b^2c + c^2a + c^2b = 6,000,000.\]

**Variant**

Find the numbber of triples of nonnegaive integers $(a,b,c)$ satisfying $a + b + c = 300$ and \[a^2b + a^2c + b^2a + b^2c + c^2a + c^2b = 6,000,000.\]

Answer-preserving: `yes / no` — reason:

## aime-2025:13|typos|t1

**Original**

Alex divides a disk into four quadrants with two perpendicular diameters intersecting at the center of the disk. He draws $25$ more lines segments through the disk, drawing each segment by selecting two points at random on the perimeter of the disk in different quadrants and connecting those two points. Find the expected number of regions into which these $27$ line segments divide the disk.

**Variant**

Alex divides a disk into four quadrants with two perpendicular diameters intersecting at the center of the disk. He draws $25$ more lines segments through the dksk, drawing each segment by selecting two points at random on the perimeter of the diks in different quadrants and connecting those two points. Finnd the expected number of regions ijto which these $27$ line segments divkde the disk.

Answer-preserving: `yes / no` — reason:
