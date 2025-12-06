package com.example.courses.controller;

import com.example.courses.model.Course;
import com.example.courses.repository.CourseRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.format.annotation.DateTimeFormat;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.time.LocalDate;
import java.util.List;
import java.util.Optional;

@RestController
@RequestMapping("/api/courses")
@CrossOrigin(origins = "*")
public class CourseController {

    @Autowired
    private CourseRepository repo;

    @PostMapping
    public ResponseEntity<Course> create(@RequestBody Course course) {
        Course saved = repo.save(course);
        return ResponseEntity.ok(saved);
    }

    @PutMapping("/{id}")
    public ResponseEntity<?> update(@PathVariable Long id, @RequestBody Course course) {
        Optional<Course> existing = repo.findById(id);
        if (!existing.isPresent()) return ResponseEntity.notFound().build();
        Course c = existing.get();
        c.setName(course.getName());
        c.setStartDate(course.getStartDate());
        repo.save(c);
        return ResponseEntity.ok(c);
    }

    @GetMapping("/search")
    public ResponseEntity<List<Course>> search(
            @RequestParam(required = false) String name,
            @RequestParam(required = false) @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate startDate
    ) {
        if (name != null && !name.isEmpty()) {
            return ResponseEntity.ok(repo.findByNameContainingIgnoreCase(name));
        }
        if (startDate != null) {
            return ResponseEntity.ok(repo.findByStartDate(startDate));
        }
        return ResponseEntity.ok(repo.findAll());
    }
}
