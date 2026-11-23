/**
 * Görüntü İşleme Dersi - Hafta 8 / Ödev 8.3
 * C++ Blok Benzerlik Metrikleri (SAD, SSD, ZNCC) ve Fonksiyon Göstericileri (Function Pointers)
 * 
 * Yazar: aliensarsen
 * Tarih: 23 Kasım 2026
 */

#include <iostream>
#include <fstream>
#include <vector>
#include <string>
#include <cmath>
#include <chrono>
#include <algorithm>
#include <iomanip>

// PPM / PGM Görüntü Yapısı
struct ImageGray {
    int width = 0;
    int height = 0;
    std::vector<uint8_t> data;

    uint8_t at(int y, int x) const {
        return data[y * width + x];
    }
};

// PPM okuyucu (Tsukuba scene1.row3.col*.ppm dosyasını griye çevirerek yükler)
bool load_ppm_to_gray(const std::string& path, ImageGray& img) {
    std::ifstream file(path, std::ios::binary);
    if (!file.is_open()) return false;

    std::string magic;
    file >> magic;
    if (magic != "P6") return false;

    // Yorum satırlarını atla
    char ch;
    file.get(ch);
    while (file.peek() == '#') {
        std::string comment;
        std::getline(file, comment);
    }

    int w, h, max_val;
    file >> w >> h >> max_val;
    file.get(); // Boşluk karakterini oku

    img.width = w;
    img.height = h;
    img.data.resize(w * h);

    std::vector<uint8_t> rgb(w * h * 3);
    file.read(reinterpret_cast<char*>(rgb.data()), w * h * 3);

    for (int i = 0; i < w * h; ++i) {
        uint8_t r = rgb[i * 3 + 0];
        uint8_t g = rgb[i * 3 + 1];
        uint8_t b = rgb[i * 3 + 2];
        // BT.601 standardı
        img.data[i] = static_cast<uint8_t>(0.299f * r + 0.587f * g + 0.114f * b + 0.5f);
    }
    return true;
}

// Disparite haritasını PGM olarak kaydetme
bool save_pgm(const std::string& path, const std::vector<float>& disp, int w, int h, float max_disp) {
    std::ofstream file(path, std::ios::binary);
    if (!file.is_open()) return false;

    file << "P5\n" << w << " " << h << "\n255\n";
    std::vector<uint8_t> out(w * h);
    for (int i = 0; i < w * h; ++i) {
        float val = disp[i];
        if (val < 0.0f) val = 0.0f;
        if (val > max_disp) val = max_disp;
        out[i] = static_cast<uint8_t>((val / max_disp) * 255.0f);
    }
    file.write(reinterpret_cast<const char*>(out.data()), w * h);
    return true;
}

// ============================================================================
// HOCANIN İSTEDİĞİ FONKSİYON GÖSTERİCİSİ (FUNCTION POINTER) TANIMI
// Benzer parametre sayısı ve türleri ile prototip
// ============================================================================
typedef double (*SimilarityMetricFunc)(const ImageGray& left,
                                       const ImageGray& right,
                                       int xl, int yl,
                                       int xr, int yr,
                                       int win_size);

// 1. SAD: Sum of Absolute Differences
double compute_sad(const ImageGray& left,
                   const ImageGray& right,
                   int xl, int yl,
                   int xr, int yr,
                   int win_size) {
    int k = win_size / 2;
    double sum = 0.0;
    for (int dy = -k; dy <= k; ++dy) {
        int y_l = yl + dy;
        int y_r = yr + dy;
        for (int dx = -k; dx <= k; ++dx) {
            int x_l = xl + dx;
            int x_r = xr + dx;
            sum += std::abs(static_cast<int>(left.at(y_l, x_l)) - static_cast<int>(right.at(y_r, x_r)));
        }
    }
    return sum;
}

// 2. SSD: Sum of Squared Differences
double compute_ssd(const ImageGray& left,
                   const ImageGray& right,
                   int xl, int yl,
                   int xr, int yr,
                   int win_size) {
    int k = win_size / 2;
    double sum = 0.0;
    for (int dy = -k; dy <= k; ++dy) {
        int y_l = yl + dy;
        int y_r = yr + dy;
        for (int dx = -k; dx <= k; ++dx) {
            int x_l = xl + dx;
            int x_r = xr + dx;
            int diff = static_cast<int>(left.at(y_l, x_l)) - static_cast<int>(right.at(y_r, x_r));
            sum += diff * diff;
        }
    }
    return sum;
}

// 3. ZNCC: Zero-mean Normalized Cross-Correlation
double compute_zncc(const ImageGray& left,
                    const ImageGray& right,
                    int xl, int yl,
                    int xr, int yr,
                    int win_size) {
    int k = win_size / 2;
    int n = win_size * win_size;

    // Ortalama hesaplama
    double sum_l = 0.0, sum_r = 0.0;
    for (int dy = -k; dy <= k; ++dy) {
        for (int dx = -k; dx <= k; ++dx) {
            sum_l += left.at(yl + dy, xl + dx);
            sum_r += right.at(yr + dy, xr + dx);
        }
    }
    double mean_l = sum_l / n;
    double mean_r = sum_r / n;

    // Pay ve Payda hesaplama
    double numerator = 0.0;
    double var_l = 0.0;
    double var_r = 0.0;

    for (int dy = -k; dy <= k; ++dy) {
        for (int dx = -k; dx <= k; ++dx) {
            double dl = left.at(yl + dy, xl + dx) - mean_l;
            double dr = right.at(yr + dy, xr + dx) - mean_r;
            numerator += dl * dr;
            var_l += dl * dl;
            var_r += dr * dr;
        }
    }

    double denominator = std::sqrt(var_l * var_r);
    if (denominator < 1e-5) return -1.0; // Düz homojen bölge
    return numerator / denominator;
}

// Fonksiyon göstericisi alarak blok eşleştirme yapan genel motor
void stereo_match_with_function_pointer(
    const ImageGray& left,
    const ImageGray& right,
    SimilarityMetricFunc metric_ptr,
    bool is_correlation,
    int win_size,
    int max_disp,
    std::vector<float>& disparity_out)
{
    int w = left.width;
    int h = left.height;
    int k = win_size / 2;
    disparity_out.assign(w * h, 0.0f);

    for (int y = k; y < h - k; ++y) {
        for (int x = k + max_disp; x < w - k; ++x) {
            double best_score = is_correlation ? -2.0 : 1e12;
            int best_d = 0;

            for (int d = 0; d < max_disp; ++d) {
                int xr = x - d;
                // Fonksiyon göstericisi üzerinden çağırma (Dispatch)
                double score = metric_ptr(left, right, x, y, xr, y, win_size);

                if (is_correlation) {
                    if (score > best_score) {
                        best_score = score;
                        best_d = d;
                    }
                } else {
                    if (score < best_score) {
                        best_score = score;
                        best_d = d;
                    }
                }
            }
            disparity_out[y * w + x] = static_cast<float>(best_d);
        }
    }
}

// Metrik Bilgi Yapısı
struct MetricDispatchEntry {
    std::string name;
    SimilarityMetricFunc func_ptr;
    bool is_correlation;
};

int main(int argc, char** argv) {
    std::cout << "======================================================================\n";
    std::cout << "  Hafta 8 - Odev 8.3: C++ Fonksiyon Gostericileri ile Benzerlik Analizi\n";
    std::cout << "======================================================================\n\n";

    std::string sol_yol = "Hafta_8/girdi/scene1.row3.col1.ppm";
    std::string sag_yol = "Hafta_8/girdi/scene1.row3.col3.ppm";

    // Dosya bulucu
    std::ifstream test(sol_yol);
    if (!test.is_open()) {
        sol_yol = "../girdi/scene1.row3.col1.ppm";
        sag_yol = "../girdi/scene1.row3.col3.ppm";
    }

    ImageGray left, right;
    if (!load_ppm_to_gray(sol_yol, left) || !load_ppm_to_gray(sag_yol, right)) {
        std::cerr << "[HATA] PPM dosyalari okunamadi: " << sol_yol << "\n";
        return 1;
    }

    std::cout << "[BILGI] Sol Resim yuklendi: " << left.width << "x" << left.height << "\n";
    std::cout << "[BILGI] Sag Resim yuklendi: " << right.width << "x" << right.height << "\n";

    const int win_size = 9;
    const int max_disp = 32;

    // FONKSİYON GÖSTERİCİLERİ TABLOSU (DISPATCH TABLE)
    std::vector<MetricDispatchEntry> dispatch_table = {
        {"SAD  (Sum of Absolute Differences)",       compute_sad,  false},
        {"SSD  (Sum of Squared Differences)",        compute_ssd,  false},
        {"ZNCC (Zero-mean Normalized Cross-Corr)",  compute_zncc, true}
    };

    std::vector<float> disp_map;

    for (const auto& entry : dispatch_table) {
        std::cout << "\n[TEST] Metrik Calistiriliyor: " << entry.name << "...\n";
        auto t0 = std::chrono::high_resolution_clock::now();

        // Fonksiyon göstericisi (entry.func_ptr) parametre olarak aktarılıyor
        stereo_match_with_function_pointer(left, right, entry.func_ptr, entry.is_correlation, win_size, max_disp, disp_map);

        auto t1 = std::chrono::high_resolution_clock::now();
        double ms = std::chrono::duration<double, std::milli>(t1 - t0).count();

        std::cout << "       -> Sure: " << std::fixed << std::setprecision(2) << ms << " ms\n";

        std::string cikti_dosya = "Hafta_8/8.3/cikti/cpp_disparite_" + entry.name.substr(0, 4) + ".pgm";
        save_pgm(cikti_dosya, disp_map, left.width, left.height, max_disp);
        std::cout << "       -> Kaydedildi: " << cikti_dosya << "\n";
    }

    std::cout << "\n[BASARILI] C++ Fonksiyon Gostericileri ile tum metrikler tamamlandi.\n";
    return 0;
}
