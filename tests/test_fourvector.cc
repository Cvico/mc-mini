#include "mcmini/FourVector.h"
#include <iostream>

int main() {
    FourVector<double> p1{5.0, 0.0, 3.0, 0.0};
    FourVector<double> p2{5.0, 0.0, -3.0, 0.0};
    auto total = sum(p1, p2);        // type is deduced: FourVector<double>
    std::cout << total.E << " " << total.py << std::endl;   // 10 0
    
    return 0;
}
